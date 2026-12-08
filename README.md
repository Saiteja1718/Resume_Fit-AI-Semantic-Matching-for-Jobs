# 🚀 Resume Fit - AI Semantic Matching for Jobs

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115.2-green.svg)](https://fastapi.tiangolo.com/)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

An AI-powered job application assistant that uses semantic matching to analyze resumes against job descriptions, automatically applies to matching positions, and generates optimized resumes for better job fit.

![JobAI Copilot](https://img.shields.io/badge/Status-Active-success)

## ✨ Features

### 🎯 Core Functionality
- **AI-Powered Resume Analysis**: Uses sentence transformers and semantic similarity to match resumes with job descriptions
- **Automatic Job Application**: Auto-applies to jobs with 75%+ match score
- **Smart Resume Generation**: Creates optimized resumes for jobs with 65-75% match by adding missing keywords
- **30 Pre-loaded Job Descriptions**: Tech jobs across Python, Full Stack, ML, DevOps, and more
- **Real-time Statistics Dashboard**: Track applications, generated resumes, and success rates

### 🔐 User Management
- **Authentication System**: Secure signup and login with password hashing
- **User Profiles**: Multi-step profile creation with skills, experience, and preferences
- **Session Management**: Persistent user sessions across pages

### 📊 Database & Storage
- **SQLite Database**: Persistent storage for users, resumes, applications, and job descriptions
- **File Management**: Organized storage for uploaded PDFs and generated DOCX files
- **Application Tracking**: Complete history of all job applications with timestamps and scores

### 🎨 Modern UI
- **Responsive Design**: Beautiful, modern interface with glassmorphism effects
- **Dark Theme**: Eye-friendly dark mode with vibrant accent colors
- **Interactive Dashboard**: Real-time stats, recent activity, and quick actions
- **Multi-page Navigation**: Dedicated pages for uploads, applications, and resume management

## 🏗️ Architecture

```mermaid
graph TB
    subgraph "Frontend - Port 8080"
        A[Login Page] --> B[Profile Setup]
        B --> C[Dashboard]
        C --> D[Upload Resume]
        C --> E[Applied Jobs]
        C --> F[Generated Resumes]
        C --> G[My Resumes]
    end
    
    subgraph "Backend - Port 8000"
        H[FastAPI Server]
        I[SQLite Database]
        J[AI Models]
        K[File Storage]
    end
    
    D --> H
    E --> H
    F --> H
    G --> H
    
    H --> I
    H --> J
    H --> K
    
    J --> L[Sentence Transformers]
    J --> M[Scikit-learn]
    
    I --> N[Users Table]
    I --> O[Resumes Table]
    I --> P[Applications Table]
    I --> Q[Job Descriptions]
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip (Python package manager)
- Git

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/Saiteja1718/Resume_Fit-AI-Semantic-Matching-for-Jobs.git
cd Resume_Fit-AI-Semantic-Matching-for-Jobs
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

> **Important**: If you encounter numpy compatibility issues, run:
```bash
pip install numpy==1.26.4
pip install xxhash --no-cache-dir
```

3. **Start the Backend Server**
```bash
cd backend
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

Backend will be available at: http://127.0.0.1:8000

4. **Start the Frontend Server** (in a new terminal)
```bash
cd Resume_Fit-AI-Semantic-Matching-for-Jobs
python -m http.server 8080
```

Frontend will be available at: http://localhost:8080

5. **Access the Application**

Open your browser and go to: http://localhost:8080/login.html

## GitHub Pages deployment

The frontend is live at:
https://saiteja1718.github.io/Resume_Fit-AI-Semantic-Matching-for-Jobs/

Pages currently publishes from the `gh-pages` branch, at `/`. That branch contains
only the four active HTML pages, `config.js`, and `.nojekyll`. Changes to `main`
do not automatically update this published snapshot; copy the updated frontend
files to `gh-pages` and push that branch to publish an update.

The initial custom Actions deployment was blocked by a GitHub account billing
lock. Branch-based Pages publishing succeeded. An optional manual deployment
workflow remains in `.github/workflows/pages.yml`: after resolving the account
issue, select **GitHub Actions** in **Settings → Pages**, then run that workflow.

GitHub Pages hosts static files; the FastAPI backend and SQLite database require
separate hosting. Once an HTTPS backend is available, set its URL in the published
`config.js`. If using the optional Actions workflow, set the repository Actions
variable `RESUME_FIT_API_URL` instead and rerun that workflow. Until then, the
public login page explains that sign-in and resume matching are unavailable.
Local development still uses `http://127.0.0.1:8000`.

## Current free demo connection

The GitHub Pages frontend currently connects to a local FastAPI backend through
a free Cloudflare Quick Tunnel. Signup and login work while both the backend and
the tunnel are running on this computer. This is a temporary demo connection,
not independent cloud hosting: shutdown, sleep, or stopping either process makes
the API unavailable. Restarting the tunnel produces a new HTTPS URL, which must
be updated in the published `gh-pages` branch's `config.js`.

The public demo keeps its database and uploads separately in
`.runtime/public-backend/` (ignored by Git). Existing local-development accounts
are separate; create an account on the public site to use the demo.

To restart the same backend from the repository root:

```bash
cd backend
RESUME_FIT_STORAGE_DIR="$PWD/../.runtime/public-backend" HF_HOME="$PWD/.cache/huggingface" ../.venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8001
```

In another terminal, run `cloudflared tunnel --url http://127.0.0.1:8001`
(or `/tmp/resume-fit-cloudflared tunnel --url http://127.0.0.1:8001` while the
downloaded demo client exists), then publish its new URL in `config.js`.

## Free cloud backend without persistent accounts

`Dockerfile` and `requirements-cloud.txt` package the complete API for a free
Docker web service. The cloud image uses an ONNX version of the same MiniLM model
instead of PyTorch to reduce memory use. Local development keeps its original
Sentence Transformers runtime.

To deploy on Render Free:

1. Sign in at https://dashboard.render.com/ and create a **Web Service** from this
   public GitHub repository, using the `main` branch and the Docker runtime.
2. Select the **Free** instance. Do not add a disk or database service. The
   container binds to Render's `PORT` automatically.
3. Wait for deployment, then check the assigned HTTPS URL and `/docs`.
4. Replace the public backend URL in `config.js` on `gh-pages` with that HTTPS
   URL and push the change. Keep the local `127.0.0.1:8000` development setting.

`render.yaml` provides the same free configuration for a Blueprint deployment.
Koyeb was checked, but this account's dashboard currently only displays an
acquisition announcement with no deployment controls.

Do not select paid compute or a disk. The app uses temporary SQLite and file
storage at `/tmp/resume-fit`; accounts and uploaded/generated files reset when
the service restarts. Visitors can sign up and log in during a running instance.
The free service can sleep when idle, so the first request may take longer.
The API retains its temporary signup and login flow, without a persistent account database.

The deployment still requires a signed-in hosting account. Preparing these files
does not create a cloud service or replace the current temporary tunnel URL.

## 📖 Usage Guide

### First Time Setup

1. **Create an Account**
   - Navigate to http://localhost:8080/login.html
   - Click "Sign up"
   - Enter your name, email, and password (minimum 6 characters)
   - Click "Create Account"

2. **Complete Your Profile**
   - After signup, you'll be redirected to the profile setup
   - Fill in your professional information across 7 steps:
     - Personal Information
     - Professional Summary
     - Skills & Expertise
     - Work Experience
     - Education
     - Certifications
     - Job Preferences
   - Click "Complete Profile"

3. **Upload Your Resume**
   - Go to "Upload Resume" from the sidebar
   - Drag & drop your PDF resume or click to browse
   - Click "Upload Resume"

4. **Auto-Analyze & Apply**
   - After upload, click "🎯 Start Auto Analysis"
   - The system will:
     - Score your resume against all 30 job descriptions
     - **Auto-apply** to jobs with 75%+ match
     - **Generate improved resumes** for jobs with 65-75% match
     - Show detailed results with scores and missing keywords

5. **Track Your Applications**
   - View all applications in "Applied Jobs"
   - Download improved resumes from "Generated Resumes"
   - Manage your uploaded resumes in "My Resumes"

### Application Flow

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant B as Backend
    participant AI as AI Engine
    participant DB as Database

    U->>F: Upload Resume (PDF)
    F->>B: POST /upload_resume
    B->>DB: Store resume metadata
    B-->>F: Resume ID + preview
    
    U->>F: Click "Auto Analysis"
    F->>B: POST /auto_analyze
    B->>AI: Score resume vs 30 JDs
    AI-->>B: Similarity scores
    
    alt Score >= 75%
        B->>DB: Create application
        B-->>F: Auto-applied
    else Score 65-75%
        B->>AI: Generate improved resume
        AI-->>B: Optimized resume
        B->>DB: Store generated resume
        B-->>F: Resume ready for download
    else Score < 65%
        B-->>F: Recommendations only
    end
    
    F-->>U: Display results
```

## 🔧 Technology Stack

### Backend
- **FastAPI**: Modern, fast web framework for building APIs
- **Uvicorn**: ASGI server for running FastAPI
- **SQLite**: Lightweight database for data persistence
- **Sentence Transformers**: Semantic text similarity using BERT models
- **Scikit-learn**: Machine learning utilities for scoring
- **PyPDF2**: PDF text extraction
- **python-docx**: DOCX file generation
- **Pydantic**: Data validation using Python type annotations

### Frontend
- **HTML5**: Semantic markup
- **CSS3**: Modern styling with custom properties and animations
- **Vanilla JavaScript**: No frameworks, pure ES6+
- **Google Fonts**: Inter font family for typography

### AI/ML
- **Sentence Transformers**: `all-MiniLM-L6-v2` model for semantic similarity
- **TF-IDF Vectorization**: Keyword-based matching
- **Cosine Similarity**: Measuring resume-JD similarity

## 📁 Project Structure

```
Resume_Fit-AI-Semantic-Matching-for-Jobs/
├── backend/
│   ├── main.py                 # FastAPI application & API endpoints
│   ├── database.py             # SQLite database management
│   ├── schemas.py              # Pydantic models for validation
│   ├── model.py                # AI scoring engine
│   ├── improver.py             # Resume improvement logic
│   ├── resume_parser.py        # PDF parsing utilities
│   ├── auto_apply.py           # Application logging
│   └── storage/
│       ├── jobai.db            # SQLite database (auto-created)
│       ├── resumes/            # Uploaded PDF files
│       ├── generated/          # Generated DOCX resumes
│       └── logs/               # Application logs
├── app.html                    # Main dashboard UI
├── login.html                  # Authentication page
├── profile.html                # Profile setup page
├── index.html                  # Landing/redirect page
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## 🔌 API Endpoints

### Authentication
- `POST /auth/signup` - Create new user account
- `POST /auth/login` - Authenticate user
- `GET /profile/check` - Check if profile is completed

### Profile Management
- `POST /profile/create` - Create/update user profile
- `GET /profile` - Get user profile data

### Resume Operations
- `POST /upload_resume` - Upload PDF resume
- `GET /uploaded_resumes` - Get all uploaded resumes
- `DELETE /uploaded_resumes/{resume_id}` - Delete uploaded resume

### Job Matching
- `POST /auto_analyze` - Analyze resume against all jobs
- `POST /analyze` - Analyze resume against specific JDs
- `GET /job_descriptions` - Get all pre-loaded job descriptions

### Applications
- `POST /auto_apply` - Apply to a job
- `GET /applied_jobs` - Get all job applications
- `DELETE /applied_jobs/{application_id}` - Delete application

### Resume Generation
- `POST /improve` - Generate improved resume
- `GET /generated_resumes` - Get all generated resumes
- `GET /download/{improved_resume_id}` - Download generated resume
- `DELETE /generated_resumes/{improved_resume_id}` - Delete generated resume

### Statistics
- `GET /stats` - Get user statistics (applications, resumes, etc.)

## 🎯 Scoring Algorithm

The system uses a hybrid approach combining semantic similarity and keyword matching:

1. **Semantic Similarity (70% weight)**
   - Uses Sentence Transformers (`all-MiniLM-L6-v2`)
   - Computes cosine similarity between resume and JD embeddings
   - Captures contextual meaning beyond exact keyword matches

2. **Keyword Matching (30% weight)**
   - TF-IDF vectorization of resume and JD
   - Identifies missing important keywords
   - Provides actionable improvement suggestions

3. **Final Score Calculation**
   ```python
   final_score = (semantic_score * 0.7) + (keyword_score * 0.3)
   ```

4. **Action Thresholds**
   - **≥ 75%**: Auto-apply to job
   - **65-75%**: Generate improved resume
   - **< 65%**: Provide recommendations only

## 🛠️ Troubleshooting

### "Failed to fetch" Error
- Ensure both backend (port 8000) and frontend (port 8080) servers are running
- Check browser console (F12) for detailed error messages
- Verify backend is accessible: http://127.0.0.1:8000/

### Numpy Compatibility Error
```bash
pip install numpy==1.26.4
```

### xxhash Import Error
```bash
pip uninstall xxhash -y
pip install xxhash --no-cache-dir
```

### Database Issues
Delete `backend/storage/jobai.db` and restart - it will be recreated automatically with seed data.

### Port Already in Use
Change the port numbers in the startup commands:
```bash
# Backend
uvicorn main:app --reload --host 127.0.0.1 --port 8001

# Frontend
python -m http.server 8081
```

Then update the `API` constant in HTML files to match the new backend port.

## 📊 Database Schema

### Users Table
- `user_id` (PRIMARY KEY)
- `email` (UNIQUE)
- `password_hash`
- `full_name`
- `created_at`
- `last_login`

### User Profiles Table
- `user_id` (FOREIGN KEY)
- `phone`, `location`, `linkedin`, `github`, `portfolio`
- `professional_summary`
- `skills` (JSON)
- `experience` (JSON)
- `education` (JSON)
- `certifications` (JSON)
- `job_preferences` (JSON)

### Uploaded Resumes Table
- `resume_id` (PRIMARY KEY)
- `user_id` (FOREIGN KEY)
- `filename`
- `file_path`
- `uploaded_at`
- `text_preview`

### Applied Jobs Table
- `application_id` (PRIMARY KEY)
- `user_id` (FOREIGN KEY)
- `resume_id` (FOREIGN KEY)
- `job_title`
- `company`
- `job_url`
- `score`
- `applied_at`

### Generated Resumes Table
- `improved_resume_id` (PRIMARY KEY)
- `user_id` (FOREIGN KEY)
- `original_resume_id` (FOREIGN KEY)
- `download_path`
- `missing_keywords` (JSON)
- `generated_at`
- `job_title`
- `company`
- `original_score`

### Job Descriptions Table
- `job_id` (PRIMARY KEY)
- `job_title`
- `company`
- `description`
- `requirements`
- `job_url`

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Sentence Transformers for semantic similarity models
- FastAPI for the excellent web framework
- The open-source community for various libraries and tools

## 📧 Contact

Saiteja - [@Saiteja1718](https://github.com/Saiteja1718)

Project Link: [https://github.com/Saiteja1718/Resume_Fit-AI-Semantic-Matching-for-Jobs](https://github.com/Saiteja1718/Resume_Fit-AI-Semantic-Matching-for-Jobs)

---

**Made with ❤️ by Saiteja**
