from pydantic import BaseModel
from typing import List, Optional

class UploadResumeResponse(BaseModel):
    resume_id: str
    filename: str
    text_preview: str

class AnalyzeRequest(BaseModel):
    resume_id: str
    jds: List[str]

class JDScore(BaseModel):
    job_index: int
    job_title: str          # Add job title
    score: float
    action: str             # "auto_apply" | "improve" | "recommend_only"
    missing_keywords: List[str] = []

class AnalyzeResponse(BaseModel):
    scores: List[JDScore]

class ImproveRequest(BaseModel):
    resume_id: str
    missing_keywords: List[str]

class ImproveResponse(BaseModel):
    improved_resume_id: str
    download_path: str

class AutoApplyRequest(BaseModel):
    resume_id: str
    job_title: str
    company: str
    job_url: Optional[str] = None

class AutoApplyResponse(BaseModel):
    status: str
    message: str
    log_path: str
    application_id: str
    job_title: str
    company: str
    applied_at: str

class AppliedJob(BaseModel):
    application_id: str
    job_title: str
    company: str
    job_url: Optional[str] = None
    resume_id: str
    applied_at: str
    score: Optional[float] = None
    resume_name: Optional[str] = None

class GetAppliedJobsResponse(BaseModel):
    jobs: List[AppliedJob]

class GetGeneratedResumesResponse(BaseModel):
    resumes: List[dict]

class GetUploadedResumesResponse(BaseModel):
    resumes: List[dict]

class StatsResponse(BaseModel):
    total_applied_jobs: int
    total_generated_resumes: int
    total_uploaded_resumes: int

class JobDescription(BaseModel):
    id: int
    job_title: str
    company: str
    description: str
    requirements: str
    job_url: Optional[str] = None
    created_at: str

class GetJobDescriptionsResponse(BaseModel):
    jobs: List[JobDescription]

class AutoAnalyzeRequest(BaseModel):
    resume_id: str

class AutoAnalyzeResponse(BaseModel):
    auto_applied: List[dict]
    to_improve: List[dict]
    total_jobs_analyzed: int
    all_job_scores: Optional[List[dict]] = []

class SelectPlanRequest(BaseModel):
    plan: str  # "free", "pro", "enterprise"

class SelectPlanResponse(BaseModel):
    status: str
    message: str
    plan: str

class CurrentPlanResponse(BaseModel):
    plan: str
    usage: int  # For free plan, number of analyses this month

# Authentication schemas
class SignupRequest(BaseModel):
    email: str
    password: str
    full_name: str

class LoginRequest(BaseModel):
    email: str
    password: str

class AuthResponse(BaseModel):
    status: str
    message: str
    user_id: Optional[str] = None
    email: Optional[str] = None
    full_name: Optional[str] = None

# Profile schemas
class CreateProfileRequest(BaseModel):
    phone: Optional[str] = None
    address: Optional[str] = None
    city: Optional[str] = None
    state: Optional[str] = None
    zip_code: Optional[str] = None
    country: Optional[str] = None
    linkedin_url: Optional[str] = None
    portfolio_url: Optional[str] = None
    work_authorization: Optional[str] = None
    visa_status: Optional[str] = None
    willing_to_relocate: Optional[str] = None
    expected_salary: Optional[str] = None
    years_of_experience: Optional[int] = None
    highest_education: Optional[str] = None
    university: Optional[str] = None
    graduation_year: Optional[str] = None
    major: Optional[str] = None
    current_job_title: Optional[str] = None
    current_company: Optional[str] = None
    skills: Optional[str] = None
    certifications: Optional[str] = None
    languages: Optional[str] = None
    availability: Optional[str] = None

class ProfileResponse(BaseModel):
    status: str
    message: str
    profile: Optional[dict] = None

