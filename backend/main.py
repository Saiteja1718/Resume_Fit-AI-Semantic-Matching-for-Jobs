from fastapi import FastAPI, UploadFile, File, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from pathlib import Path
import uuid
import hashlib
import os

from schemas import (
    UploadResumeResponse, AnalyzeRequest, AnalyzeResponse, JDScore,
    ImproveRequest, ImproveResponse, AutoApplyRequest, AutoApplyResponse,
    AppliedJob, GetAppliedJobsResponse, GetGeneratedResumesResponse,
    GetUploadedResumesResponse, StatsResponse, GetJobDescriptionsResponse,
    AutoAnalyzeRequest, AutoAnalyzeResponse, JobDescription,
    SelectPlanRequest, SelectPlanResponse, CurrentPlanResponse,
    SignupRequest, LoginRequest, AuthResponse,
    CreateProfileRequest, ProfileResponse
)
from resume_parser import save_upload, extract_text_from_pdf, preview
from model import score_resume_vs_jd
from improver import synthesize_resume_text, build_docx
from auto_apply import simulate_apply
from database import Database
from datetime import datetime

APP_DIR = Path(__file__).parent
STORE = Path(os.environ.get("RESUME_FIT_STORAGE_DIR", str(APP_DIR / "storage")))
RES_DIR = STORE / "resumes"
GEN_DIR = STORE / "generated"
LOG_DIR = STORE / "logs"
DB_PATH = STORE / "jobai.db"
for directory in (STORE, RES_DIR, GEN_DIR, LOG_DIR):
    directory.mkdir(parents=True, exist_ok=True)

# Initialize database
db = Database(DB_PATH)
db.seed_job_descriptions()  # Seed with 30 job descriptions

# In-memory text store (for demo)
TEXT_DB = {}  # resume_id -> text

app = FastAPI(title="JobAI Copilot Backend", version="0.1")

# CORS for your static index.html (adjust origin if hosting elsewhere)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.post("/upload_resume", response_model=UploadResumeResponse)
async def upload_resume(file: UploadFile = File(...), user_id: str = Header(..., alias="X-User-ID")):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(400, "Upload a PDF for this demo.")
    data = await file.read()
    resume_id = str(uuid.uuid4())
    path = save_upload(data, f"{resume_id}.pdf", RES_DIR)
    try:
        text = extract_text_from_pdf(path)
    except Exception as e:
        raise HTTPException(400, f"Could not parse PDF: {e}")
    TEXT_DB[resume_id] = text
    
    # Store in database
    uploaded_at = datetime.utcnow().isoformat() + "Z"
    db.add_uploaded_resume(resume_id, user_id, file.filename, str(path), uploaded_at, preview(text, 300))
    
    return UploadResumeResponse(
        resume_id=resume_id,
        filename=file.filename,
        text_preview=preview(text, 300)
    )

@app.post("/analyze", response_model=AnalyzeResponse)
async def analyze(req: AnalyzeRequest):
    if req.resume_id not in TEXT_DB:
        raise HTTPException(404, "resume_id not found. Upload first.")
    resume_text = TEXT_DB[req.resume_id]
    scores = []
    for i, jd in enumerate(req.jds):
        score, missing = score_resume_vs_jd(resume_text, jd)
        # Extract job title from JD (first 50 chars or first line)
        job_title = jd.split('\n')[0][:50] if '\n' in jd else jd[:50]
        if score >= 85:
            action = "auto_apply"
        elif score >= 75:
            action = "improve"
        else:
            action = "recommend_only"
        scores.append(JDScore(
            job_index=i+1, 
            job_title=job_title,
            score=score, 
            action=action, 
            missing_keywords=missing
        ))
    return AnalyzeResponse(scores=scores)

@app.post("/improve", response_model=ImproveResponse)
async def improve(req: ImproveRequest, user_id: str = Header(..., alias="X-User-ID")):
    if req.resume_id not in TEXT_DB:
        raise HTTPException(404, "resume_id not found.")
    base = TEXT_DB[req.resume_id]
    improved_text = synthesize_resume_text(base, req.missing_keywords)
    # Save as DOCX (you can also return text if you prefer)
    improved_id = str(uuid.uuid4())
    out_path = GEN_DIR / f"{improved_id}.docx"
    build_docx(base, req.missing_keywords, out_path)
    # Optionally also store improved text in memory if you plan to re-run analysis
    TEXT_DB[improved_id] = improved_text
    
    # Store in database
    generated_at = datetime.utcnow().isoformat() + "Z"
    db.add_generated_resume(improved_id, user_id, req.resume_id, f"/download/{improved_id}", 
                           req.missing_keywords, generated_at)
    
    # Return a downloadable path (development only)
    return ImproveResponse(improved_resume_id=improved_id, download_path=f"/download/{improved_id}")

@app.get("/download/{improved_resume_id}")
async def download_doc(improved_resume_id: str):
    p = GEN_DIR / f"{improved_resume_id}.docx"
    if not p.exists():
        raise HTTPException(404, "File not found")
    return FileResponse(str(p), media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                        filename="improved_resume.docx")

@app.post("/auto_apply", response_model=AutoApplyResponse)
async def auto_apply(req: AutoApplyRequest, user_id: str = Header(..., alias="X-User-ID")):
    print(f"[AUTO_APPLY] Received application request for {req.job_title} at {req.company}")
    print(f"[AUTO_APPLY] Resume ID: {req.resume_id}")
    
    # Check if resume text is in memory, if not reload from disk
    if req.resume_id not in TEXT_DB:
        # Try to reload from generated resumes (improved resumes stored as .docx)
        docx_file = GEN_DIR / f"{req.resume_id}.docx"
        pdf_file = RES_DIR / f"{req.resume_id}.pdf"
        
        if docx_file.exists():
            # This is an improved resume, read from docx
            try:
                from docx import Document
                doc = Document(docx_file)
                resume_text = "\n".join([para.text for para in doc.paragraphs])
                TEXT_DB[req.resume_id] = resume_text
                print(f"[AUTO_APPLY] Reloaded improved resume from disk")
            except Exception as e:
                raise HTTPException(500, f"Failed to reload improved resume: {str(e)}")
        elif pdf_file.exists():
            # This is an original resume
            try:
                resume_text = extract_text_from_pdf(pdf_file)
                TEXT_DB[req.resume_id] = resume_text
                print(f"[AUTO_APPLY] Reloaded original resume from disk")
            except Exception as e:
                raise HTTPException(500, f"Failed to reload resume: {str(e)}")
        else:
            print(f"[AUTO_APPLY] ERROR: Resume ID {req.resume_id} not found in TEXT_DB or disk")
            raise HTTPException(404, "resume_id not found.")
    
    # Check if already applied to this job
    existing_applications = db.get_applied_jobs(user_id)
    already_applied = any(
        app['job_title'] == req.job_title and 
        app['company'] == req.company 
        for app in existing_applications
    )
    
    if already_applied:
        raise HTTPException(400, f"You have already applied to {req.job_title} at {req.company}")
    
    # Check if this is an improved resume, if so get the original resume ID
    # This ensures stats are tracked correctly by original resume
    original_resume_id = req.resume_id
    all_generated = db.get_generated_resumes(user_id)
    for gen in all_generated:
        if gen['improved_resume_id'] == req.resume_id:
            original_resume_id = gen['original_resume_id']
            print(f"[AUTO_APPLY] This is an improved resume. Original ID: {original_resume_id}")
            break
    
    # Generate application ID
    application_id = str(uuid.uuid4())
    applied_at = datetime.utcnow().isoformat() + "Z"
    
    # Recalculate score with improved resume
    resume_text = TEXT_DB[req.resume_id]
    calculated_score = 0.0
    
    # Try to find matching job description to recalculate score
    all_jobs = db.get_all_job_descriptions()
    print(f"[AUTO_APPLY] Searching for matching job in {len(all_jobs)} job descriptions")
    
    for job in all_jobs:
        if job['job_title'] == req.job_title and job['company'] == req.company:
            jd_text = f"{job['job_title']} - {job['company']}\n{job['description']}\nRequirements: {job['requirements']}"
            calculated_score, _ = score_resume_vs_jd(resume_text, jd_text)
            print(f"[AUTO_APPLY] Found matching job! Calculated score: {calculated_score}%")
            break
    
    if calculated_score == 0.0:
        print(f"[AUTO_APPLY] WARNING: No matching job found, score is 0.0")
    
    # Prepare payload with application ID
    payload = req.model_dump()
    payload["application_id"] = application_id
    payload["applied_at"] = applied_at
    payload["score"] = calculated_score
    
    # Log the application
    log = simulate_apply(LOG_DIR, payload=payload)
    print(f"[AUTO_APPLY] Application logged to: {log}")
    
    # Store in database with user_id
    db.add_applied_job(application_id, user_id, req.resume_id, req.job_title, req.company, 
                      req.job_url, calculated_score, applied_at)
    print(f"[AUTO_APPLY] Application stored in database with ID: {application_id}, User ID: {user_id}")
    
    return AutoApplyResponse(
        status="ok",
        message=f"Application submitted successfully to {req.company} for {req.job_title} (Score: {calculated_score:.1f}%)",
        log_path=str(log),
        application_id=application_id,
        job_title=req.job_title,
        company=req.company,
        applied_at=applied_at
    )

@app.get("/applied_jobs", response_model=GetAppliedJobsResponse)
async def get_applied_jobs(user_id: str = Header(..., alias="X-User-ID")):
    """Get all applied jobs for the current user"""
    jobs = db.get_applied_jobs(user_id)
    applied_jobs = [AppliedJob(**job) for job in jobs]
    return GetAppliedJobsResponse(jobs=applied_jobs)

@app.get("/generated_resumes")
async def get_generated_resumes(user_id: str = Header(..., alias="X-User-ID")):
    """Get all generated resumes for the current user"""
    resumes = db.get_generated_resumes(user_id)
    return GetGeneratedResumesResponse(resumes=resumes)

@app.delete("/generated_resumes/{improved_resume_id}")
async def delete_generated_resume(improved_resume_id: str, user_id: str = Header(..., alias="X-User-ID")):
    """Delete a generated resume (only if owned by current user)"""
    import os
    
    # Delete from database (with ownership verification)
    deleted = db.delete_generated_resume(improved_resume_id, user_id)
    
    if not deleted:
        raise HTTPException(404, "Generated resume not found or you don't have permission to delete it")
    
    # Delete the physical file if it exists
    file_path = GEN_DIR / f"{improved_resume_id}.docx"
    if file_path.exists():
        os.remove(file_path)
    
    # Remove from TEXT_DB if present
    if improved_resume_id in TEXT_DB:
        del TEXT_DB[improved_resume_id]
    
    return {"status": "ok", "message": "Generated resume deleted successfully"}

@app.delete("/applied_jobs/{application_id}")
async def delete_applied_job(application_id: str, user_id: str = Header(..., alias="X-User-ID")):
    """Delete an applied job (only if owned by current user)"""
    deleted = db.delete_applied_job(application_id, user_id)
    
    if not deleted:
        raise HTTPException(404, "Applied job not found or you don't have permission to delete it")
    
    return {"status": "ok", "message": "Applied job deleted successfully"}

@app.delete("/uploaded_resumes/{resume_id}")
async def delete_uploaded_resume(resume_id: str, user_id: str = Header(..., alias="X-User-ID")):
    """Delete an uploaded resume (only if owned by current user)"""
    import os
    
    # Delete from database (with ownership verification)
    deleted = db.delete_uploaded_resume(resume_id, user_id)
    
    if not deleted:
        raise HTTPException(404, "Uploaded resume not found or you don't have permission to delete it")
    
    # Delete the physical file if it exists
    file_path = RES_DIR / f"{resume_id}.pdf"
    if file_path.exists():
        os.remove(file_path)
    
    # Remove from TEXT_DB if present
    if resume_id in TEXT_DB:
        del TEXT_DB[resume_id]
    
    return {"status": "ok", "message": "Uploaded resume deleted successfully"}

@app.get("/uploaded_resumes")
async def get_uploaded_resumes(user_id: str = Header(..., alias="X-User-ID")):
    """Get all uploaded resumes for the current user"""
    resumes = db.get_uploaded_resumes(user_id)
    return GetUploadedResumesResponse(resumes=resumes)

@app.get("/stats", response_model=StatsResponse)
async def get_stats(user_id: str = Header(..., alias="X-User-ID")):
    """Get statistics for the current user"""
    applied_count = db.get_applied_jobs_count(user_id)
    generated_resumes = db.get_generated_resumes(user_id)
    uploaded_resumes = db.get_uploaded_resumes(user_id)
    
    return StatsResponse(
        total_applied_jobs=applied_count,
        total_generated_resumes=len(generated_resumes),
        total_uploaded_resumes=len(uploaded_resumes)
    )

@app.get("/job_descriptions", response_model=GetJobDescriptionsResponse)
async def get_job_descriptions():
    """Get all pre-loaded job descriptions"""
    jobs = db.get_all_job_descriptions()
    job_list = [JobDescription(**job) for job in jobs]
    return GetJobDescriptionsResponse(jobs=job_list)

@app.post("/auto_analyze")
async def auto_analyze(req: AutoAnalyzeRequest, user_id: str = Header(..., alias="X-User-ID")):
    """Automatically analyze resume against all JDs and apply/improve top matches"""
    
    # Check if resume text is in memory, if not reload from disk
    if req.resume_id not in TEXT_DB:
        # Try to find and reload the resume from disk
        resume_file = RES_DIR / f"{req.resume_id}.pdf"
        if not resume_file.exists():
            raise HTTPException(404, "resume_id not found. Please upload your resume again.")
        
        # Reload the resume text from disk
        try:
            resume_text = extract_text_from_pdf(resume_file)
            TEXT_DB[req.resume_id] = resume_text
        except Exception as e:
            raise HTTPException(500, f"Failed to reload resume: {str(e)}")
    
    resume_text = TEXT_DB[req.resume_id]
    
    # Get all job descriptions
    all_jobs = db.get_all_job_descriptions()
    
    # Score all jobs
    job_scores = []
    for job in all_jobs:
        jd_text = f"{job['job_title']} - {job['company']}\n{job['description']}\nRequirements: {job['requirements']}"
        score, missing = score_resume_vs_jd(resume_text, jd_text)
        job_scores.append({
            "job": job,
            "score": score,
            "missing_keywords": missing
        })
    
    # Sort by score descending
    job_scores.sort(key=lambda x: x["score"], reverse=True)
    
    auto_applied = []
    to_improve = []
    all_job_scores_list = []
    
    # Store all scores for display
    for js in job_scores:
        all_job_scores_list.append({
            "job_title": js["job"]["job_title"],
            "company": js["job"]["company"],
            "score": js["score"],
            "missing_keywords": js["missing_keywords"]
        })
    
    # Process all jobs by score
    recommendations_only = []
    
    # Get existing applications once to avoid repeated queries
    existing_applications = db.get_applied_jobs(user_id)
    print(f"[AUTO_ANALYZE] Found {len(existing_applications)} existing applications for user")
    
    for js in job_scores:
        # Check if already applied to this job (with any resume)
        already_applied = any(
            app['job_title'] == js["job"]["job_title"] and 
            app['company'] == js["job"]["company"] 
            for app in existing_applications
        )
        
        if already_applied:
            print(f"[AUTO_ANALYZE] Job '{js['job']['job_title']}' at '{js['job']['company']}' - ALREADY APPLIED")
        
        # Case 1: Score >= 75% - Auto apply immediately (if not already applied)
        if js["score"] >= 75:
            if already_applied:
                # Skip this job - already applied
                print(f"[AUTO_ANALYZE] Skipping {js['job']['job_title']} at {js['job']['company']} - already applied")
                continue
                
            application_id = str(uuid.uuid4())
            applied_at = datetime.utcnow().isoformat() + "Z"
            
            # Store in database
            db.add_applied_job(
                application_id, user_id, req.resume_id, js["job"]["job_title"], 
                js["job"]["company"], js["job"].get("job_url"), js["score"], applied_at
            )
            
            # Log the application
            payload = {
                "application_id": application_id,
                "resume_id": req.resume_id,
                "job_title": js["job"]["job_title"],
                "company": js["job"]["company"],
                "job_url": js["job"].get("job_url"),
                "score": js["score"],
                "applied_at": applied_at
            }
            simulate_apply(LOG_DIR, payload=payload)
            
            auto_applied.append({
                "application_id": application_id,
                "job_title": js["job"]["job_title"],
                "company": js["job"]["company"],
                "score": js["score"],
                "applied_at": applied_at
            })
        
        # Case 2: Score 65-75% - Generate improved resume but DON'T auto-apply
        elif 65 <= js["score"] < 75:
            improved_id = str(uuid.uuid4())
            generated_at = datetime.utcnow().isoformat() + "Z"
            
            # Generate improved resume
            base = TEXT_DB[req.resume_id]
            improved_text = synthesize_resume_text(base, js["missing_keywords"])
            out_path = GEN_DIR / f"{improved_id}.docx"
            build_docx(base, js["missing_keywords"], out_path)
            TEXT_DB[improved_id] = improved_text
            
            # Recalculate score with improved resume
            jd_text = f"{js['job']['job_title']} - {js['job']['company']}\n{js['job']['description']}\nRequirements: {js['job']['requirements']}"
            new_score, _ = score_resume_vs_jd(improved_text, jd_text)
            
            # Store generated resume in database
            db.add_generated_resume(
                improved_id, user_id, req.resume_id, f"/download/{improved_id}",
                js["missing_keywords"], generated_at, js["job"]["job_title"],
                js["job"]["company"], js["score"]
            )
            
            # Check if already applied and pass to frontend
            to_improve.append({
                "improved_resume_id": improved_id,
                "job_title": js["job"]["job_title"],
                "company": js["job"]["company"],
                "original_score": js["score"],
                "new_score": new_score,
                "missing_keywords": js["missing_keywords"],
                "download_path": f"/download/{improved_id}",
                "generated_at": generated_at,
                "auto_applied": already_applied  # This tells frontend if job was already applied to
            })
        
        # Case 3: Score < 65% - Generate recommendations only (no application)
        elif js["score"] < 65:
            recommendations_only.append({
                "job_title": js["job"]["job_title"],
                "company": js["job"]["company"],
                "score": js["score"],
                "missing_keywords": js["missing_keywords"]
            })
    
    return {
        "auto_applied": auto_applied,
        "to_improve": to_improve,
        "recommendations_only": recommendations_only,
        "total_jobs_analyzed": len(all_jobs),
        "all_job_scores": all_job_scores_list
    }

@app.get("/")
def root():
    return {
        "status": "ok",
        "service": "JobAI Copilot Backend",
        "try": ["/upload_resume", "/analyze", "/improve", "/auto_apply", "/docs"]
    }

# Subscription Management (Simple in-memory store for demo)
USER_SUBSCRIPTION = {"plan": "free", "usage": 0}  # Default free plan

@app.post("/subscription/select", response_model=SelectPlanResponse)
async def select_plan(req: SelectPlanRequest):
    """Select a subscription plan"""
    valid_plans = ["free", "pro", "enterprise"]
    
    if req.plan not in valid_plans:
        raise HTTPException(400, f"Invalid plan. Choose from: {', '.join(valid_plans)}")
    
    USER_SUBSCRIPTION["plan"] = req.plan
    USER_SUBSCRIPTION["usage"] = 0  # Reset usage counter
    
    messages = {
        "free": "You're on the Free plan with 5 analyses per month.",
        "pro": "Welcome to Pro! Enjoy unlimited analyses and auto-apply features.",
        "enterprise": "Thank you for your interest! Our team will contact you shortly."
    }
    
    return SelectPlanResponse(
        status="success",
        message=messages[req.plan],
        plan=req.plan
    )

@app.get("/subscription/current", response_model=CurrentPlanResponse)
async def get_current_plan():
    """Get current subscription plan"""
    return CurrentPlanResponse(
        plan=USER_SUBSCRIPTION["plan"],
        usage=USER_SUBSCRIPTION["usage"]
    )

# Authentication Endpoints
def hash_password(password: str) -> str:
    """Hash password using SHA-256"""
    return hashlib.sha256(password.encode()).hexdigest()

@app.post("/auth/signup", response_model=AuthResponse)
async def signup(req: SignupRequest):
    """Register a new user"""
    # Validate email format
    if "@" not in req.email or "." not in req.email:
        raise HTTPException(400, "Invalid email format")
    
    # Validate password length
    if len(req.password) < 6:
        raise HTTPException(400, "Password must be at least 6 characters long")
    
    # Check if user already exists
    existing_user = db.get_user_by_email(req.email)
    if existing_user:
        raise HTTPException(400, "User with this email already exists")
    
    # Create new user
    user_id = str(uuid.uuid4())
    password_hash = hash_password(req.password)
    
    success = db.create_user(user_id, req.email, password_hash, req.full_name)
    
    if success:
        return AuthResponse(
            status="success",
            message="Account created successfully!",
            user_id=user_id,
            email=req.email,
            full_name=req.full_name
        )
    else:
        raise HTTPException(500, "Failed to create user account")

@app.post("/auth/login", response_model=AuthResponse)
async def login(req: LoginRequest):
    """Login an existing user"""
    # Get user by email
    user = db.get_user_by_email(req.email)
    
    if not user:
        raise HTTPException(401, "Invalid email or password")
    
    # Verify password
    password_hash = hash_password(req.password)
    if password_hash != user["password_hash"]:
        raise HTTPException(401, "Invalid email or password")
    
    # Update last login
    db.update_last_login(req.email)
    
    return AuthResponse(
        status="success",
        message="Login successful!",
        user_id=user["user_id"],
        email=user["email"],
        full_name=user["full_name"]
    )

# Profile endpoints
@app.post("/profile/create", response_model=ProfileResponse)
async def create_profile(req: CreateProfileRequest, user_id: str = Header(..., alias="X-User-ID")):
    """Create or update user profile"""
    profile_data = req.dict()
    
    success = db.create_user_profile(user_id, profile_data)
    
    if success:
        return ProfileResponse(
            status="success",
            message="Profile saved successfully!"
        )
    else:
        raise HTTPException(500, "Failed to save profile")

@app.get("/profile", response_model=ProfileResponse)
async def get_profile(user_id: str = Header(..., alias="X-User-ID")):
    """Get user profile"""
    profile = db.get_user_profile(user_id)
    
    if profile:
        return ProfileResponse(
            status="success",
            message="Profile retrieved",
            profile=profile
        )
    else:
        return ProfileResponse(
            status="not_found",
            message="Profile not found"
        )

@app.get("/profile/check")
async def check_profile_completion(user_id: str = Header(..., alias="X-User-ID")):
    """Check if user has completed their profile"""
    is_completed = db.is_profile_completed(user_id)
    
    return {
        "profile_completed": is_completed
    }

if __name__ == "__main__":
    import uvicorn
    print("Starting uvicorn server...")
    try:
        uvicorn.run(app, host="0.0.0.0", port=8000, log_level="info")
    except Exception as e:
        print(f"Error starting server: {e}")
        import traceback
        traceback.print_exc()
