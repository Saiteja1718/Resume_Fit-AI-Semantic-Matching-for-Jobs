import sqlite3
from pathlib import Path
from typing import List, Optional
from datetime import datetime
import json

class Database:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.init_db()
    
    def get_connection(self):
        return sqlite3.connect(str(self.db_path))
    
    def init_db(self):
        """Initialize database tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Applied jobs table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS applied_jobs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                application_id TEXT UNIQUE NOT NULL,
                user_id TEXT NOT NULL,
                resume_id TEXT NOT NULL,
                job_title TEXT NOT NULL,
                company TEXT NOT NULL,
                job_url TEXT,
                score REAL,
                applied_at TEXT NOT NULL,
                status TEXT DEFAULT 'applied'
            )
        """)
        
        # Generated resumes table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS generated_resumes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                improved_resume_id TEXT UNIQUE NOT NULL,
                user_id TEXT NOT NULL,
                original_resume_id TEXT NOT NULL,
                download_path TEXT NOT NULL,
                missing_keywords TEXT,
                generated_at TEXT NOT NULL,
                job_title TEXT,
                company TEXT,
                original_score REAL
            )
        """)
        
        # Uploaded resumes table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS uploaded_resumes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                resume_id TEXT UNIQUE NOT NULL,
                user_id TEXT NOT NULL,
                filename TEXT NOT NULL,
                file_path TEXT NOT NULL,
                uploaded_at TEXT NOT NULL,
                text_preview TEXT
            )
        """)
        
        # Job descriptions table (pre-loaded JDs)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS job_descriptions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                job_title TEXT NOT NULL,
                company TEXT NOT NULL,
                description TEXT NOT NULL,
                requirements TEXT NOT NULL,
                job_url TEXT,
                created_at TEXT NOT NULL
            )
        """)
        
        # Users table for authentication
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                full_name TEXT NOT NULL,
                created_at TEXT NOT NULL,
                last_login TEXT
            )
        """)
        
        # User profile table for detailed information
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS user_profile (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id TEXT UNIQUE NOT NULL,
                -- My Information
                hear_about_us TEXT,
                country TEXT,
                first_name TEXT,
                last_name TEXT,
                address TEXT,
                address2 TEXT,
                city TEXT,
                state TEXT,
                zip_code TEXT,
                phone_type TEXT,
                country_code TEXT,
                phone TEXT,
                phone_ext TEXT,
                -- My Experience
                work_experience TEXT,
                highest_education TEXT,
                university TEXT,
                graduation_year TEXT,
                major TEXT,
                languages TEXT,
                skills TEXT,
                linkedin_url TEXT,
                portfolio_url TEXT,
                -- Application Questions
                sponsorship_required TEXT,
                contractual_restrictions TEXT,
                previously_employed TEXT,
                conflict_of_interest TEXT,
                current_degree TEXT,
                remain_enrolled TEXT,
                years_of_experience INTEGER,
                availability TEXT,
                expected_salary TEXT,
                -- Voluntary Disclosures
                ethnicity TEXT,
                race TEXT,
                gender TEXT,
                hispanic_latino TEXT,
                veteran_status TEXT,
                -- Self Identify
                preferred_language TEXT,
                disability_name TEXT,
                employee_id TEXT,
                disability_date TEXT,
                disability_status TEXT,
                profile_completed INTEGER DEFAULT 0,
                created_at TEXT NOT NULL,
                updated_at TEXT,
                FOREIGN KEY (user_id) REFERENCES users(user_id)
            )
        """)
        
        conn.commit()
        conn.close()
    
    # Applied Jobs methods
    def add_applied_job(self, application_id: str, user_id: str, resume_id: str, job_title: str, 
                       company: str, job_url: Optional[str], score: float, applied_at: str):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO applied_jobs 
            (application_id, user_id, resume_id, job_title, company, job_url, score, applied_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """, (application_id, user_id, resume_id, job_title, company, job_url, score, applied_at))
        conn.commit()
        conn.close()
    
    def get_applied_jobs(self, user_id: str) -> List[dict]:
        conn = self.get_connection()
        cursor = conn.cursor()
        # Join with uploaded_resumes to get the filename
        # If it's an improved resume, join with generated_resumes then uploaded_resumes to get original filename
        cursor.execute("""
            SELECT aj.application_id, aj.resume_id, aj.job_title, aj.company, aj.job_url, 
                   aj.score, aj.applied_at, aj.status,
                   COALESCE(
                       ur.filename, 
                       (SELECT ur2.filename FROM generated_resumes gr 
                        JOIN uploaded_resumes ur2 ON gr.original_resume_id = ur2.resume_id 
                        WHERE gr.improved_resume_id = aj.resume_id AND gr.user_id = ?),
                       'Resume'
                   ) as resume_name
            FROM applied_jobs aj
            LEFT JOIN uploaded_resumes ur ON aj.resume_id = ur.resume_id AND ur.user_id = ?
            WHERE aj.user_id = ? 
            ORDER BY aj.applied_at DESC
        """, (user_id, user_id, user_id))
        
        jobs = []
        for row in cursor.fetchall():
            jobs.append({
                "application_id": row[0],
                "resume_id": row[1],
                "job_title": row[2],
                "company": row[3],
                "job_url": row[4],
                "score": row[5],
                "applied_at": row[6],
                "status": row[7],
                "resume_name": row[8]
            })
        conn.close()
        return jobs
    
    def get_applied_jobs_count(self, user_id: str) -> int:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM applied_jobs WHERE user_id = ?", (user_id,))
        count = cursor.fetchone()[0]
        conn.close()
        return count
    
    # Generated Resumes methods
    def add_generated_resume(self, improved_resume_id: str, user_id: str, original_resume_id: str,
                            download_path: str, missing_keywords: List[str], 
                            generated_at: str, job_title: str = None, company: str = None,
                            original_score: float = None):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO generated_resumes 
            (improved_resume_id, user_id, original_resume_id, download_path, missing_keywords, 
             generated_at, job_title, company, original_score)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (improved_resume_id, user_id, original_resume_id, download_path, 
              json.dumps(missing_keywords), generated_at, job_title, company, original_score))
        conn.commit()
        conn.close()
    
    def get_generated_resumes(self, user_id: str) -> List[dict]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT improved_resume_id, original_resume_id, download_path, 
                   missing_keywords, generated_at, job_title, company, original_score
            FROM generated_resumes WHERE user_id = ? ORDER BY generated_at DESC
        """, (user_id,))
        
        resumes = []
        for row in cursor.fetchall():
            resumes.append({
                "improved_resume_id": row[0],
                "original_resume_id": row[1],
                "download_path": row[2],
                "missing_keywords": json.loads(row[3]),
                "generated_at": row[4],
                "job_title": row[5],
                "company": row[6],
                "original_score": row[7]
            })
        conn.close()
        return resumes
    
    def delete_generated_resume(self, improved_resume_id: str, user_id: str) -> bool:
        """Delete a generated resume by its improved_resume_id (only if owned by user)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM generated_resumes WHERE improved_resume_id = ? AND user_id = ?", (improved_resume_id, user_id))
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return deleted
    
    # Uploaded Resumes methods
    def add_uploaded_resume(self, resume_id: str, user_id: str, filename: str, file_path: str, 
                           uploaded_at: str, text_preview: str):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO uploaded_resumes 
            (resume_id, user_id, filename, file_path, uploaded_at, text_preview)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (resume_id, user_id, filename, file_path, uploaded_at, text_preview))
        conn.commit()
        conn.close()
    
    def get_uploaded_resumes(self, user_id: str) -> List[dict]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT resume_id, filename, file_path, uploaded_at, text_preview
            FROM uploaded_resumes WHERE user_id = ? ORDER BY uploaded_at DESC
        """, (user_id,))
        
        resumes = []
        for row in cursor.fetchall():
            resumes.append({
                "resume_id": row[0],
                "filename": row[1],
                "file_path": row[2],
                "uploaded_at": row[3],
                "text_preview": row[4]
            })
        conn.close()
        return resumes
    
    def delete_uploaded_resume(self, resume_id: str, user_id: str) -> bool:
        """Delete an uploaded resume by its resume_id (only if owned by user)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM uploaded_resumes WHERE resume_id = ? AND user_id = ?", (resume_id, user_id))
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return deleted
    
    def delete_applied_job(self, application_id: str, user_id: str) -> bool:
        """Delete an applied job by its application_id (only if owned by user)"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM applied_jobs WHERE application_id = ? AND user_id = ?", (application_id, user_id))
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        return deleted
    
    # Job Descriptions methods
    def add_job_description(self, job_title: str, company: str, description: str,
                           requirements: str, job_url: Optional[str] = None):
        conn = self.get_connection()
        cursor = conn.cursor()
        created_at = datetime.utcnow().isoformat() + "Z"
        cursor.execute("""
            INSERT INTO job_descriptions 
            (job_title, company, description, requirements, job_url, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (job_title, company, description, requirements, job_url, created_at))
        conn.commit()
        conn.close()
    
    def get_all_job_descriptions(self) -> List[dict]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, job_title, company, description, requirements, job_url, created_at
            FROM job_descriptions ORDER BY id
        """)
        
        jobs = []
        for row in cursor.fetchall():
            jobs.append({
                "id": row[0],
                "job_title": row[1],
                "company": row[2],
                "description": row[3],
                "requirements": row[4],
                "job_url": row[5],
                "created_at": row[6]
            })
        conn.close()
        return jobs
    
    def seed_job_descriptions(self):
        """Seed the database with 30 job descriptions"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Check if already seeded
        cursor.execute("SELECT COUNT(*) FROM job_descriptions")
        if cursor.fetchone()[0] > 0:
            conn.close()
            return
        
        jobs = [
            # Tech Jobs
            ("Senior Python Developer", "Tech Corp", 
             "Build scalable backend systems", 
             "Python, FastAPI, Django, PostgreSQL, AWS, Docker, Kubernetes, REST APIs, Microservices, CI/CD"),
            
            ("Full Stack Engineer", "StartupXYZ",
             "Develop end-to-end web applications",
             "React, TypeScript, Node.js, Express, MongoDB, GraphQL, AWS, Jest, Docker"),
            
            ("Machine Learning Engineer", "AI Solutions",
             "Design and deploy ML models",
             "Python, TensorFlow, PyTorch, Scikit-learn, NLP, Computer Vision, MLOps, AWS SageMaker, Kubernetes"),
            
            ("DevOps Engineer", "Cloud Systems Inc",
             "Manage infrastructure and deployments",
             "AWS, Azure, Terraform, Ansible, Jenkins, Docker, Kubernetes, Python, Bash, CI/CD pipelines"),
            
            ("Data Scientist", "DataTech",
             "Analyze data and build predictive models",
             "Python, R, SQL, Pandas, NumPy, Machine Learning, Statistical Analysis, Tableau, Big Data"),
            
            ("Frontend Developer", "WebStudio",
             "Create beautiful user interfaces",
             "React, Vue.js, TypeScript, HTML5, CSS3, Tailwind, Redux, Webpack, Jest, Responsive Design"),
            
            ("Backend Engineer", "ServerSide Co",
             "Build robust server applications",
             "Node.js, Express, Python, FastAPI, PostgreSQL, Redis, RabbitMQ, Microservices, REST APIs"),
            
            ("Cloud Architect", "Enterprise Cloud",
             "Design cloud infrastructure solutions",
             "AWS, Azure, GCP, Terraform, CloudFormation, Lambda, S3, EC2, VPC, Security, Cost Optimization"),
            
            ("Software Engineer", "InnovateTech",
             "Develop cutting-edge software solutions",
             "Python, Java, C++, Algorithms, Data Structures, Git, Agile, Testing, Design Patterns"),
            
            ("Mobile Developer", "AppMakers",
             "Build native mobile applications",
             "React Native, Flutter, Swift, Kotlin, iOS, Android, Firebase, REST APIs, Mobile UI/UX"),
            
            ("QA Automation Engineer", "Quality First",
             "Automate testing processes",
             "Selenium, Cypress, Python, JavaScript, Jenkins, CI/CD, Test Automation, API Testing, Agile"),
            
            ("Database Administrator", "DataSafe",
             "Manage and optimize databases",
             "PostgreSQL, MySQL, MongoDB, SQL Server, Database Design, Performance Tuning, Backup, Security"),
            
            ("Security Engineer", "SecureTech",
             "Protect systems from threats",
             "Cybersecurity, Penetration Testing, Python, Network Security, SIEM, Incident Response, Compliance"),
            
            ("Site Reliability Engineer", "UpTime Co",
             "Ensure system reliability",
             "Linux, Python, Kubernetes, Docker, Monitoring, Grafana, Prometheus, Incident Management, On-call"),
            
            ("AI Research Engineer", "AI Labs",
             "Research advanced AI algorithms",
             "Python, Deep Learning, NLP, Computer Vision, Research, Publications, TensorFlow, PyTorch"),
            
            # More diverse roles
            ("Product Manager", "ProductHub",
             "Lead product development lifecycle",
             "Product Strategy, Roadmap, User Stories, Agile, Analytics, Stakeholder Management, A/B Testing"),
            
            ("UX/UI Designer", "DesignStudio",
             "Create user-centered designs",
             "Figma, Adobe XD, Sketch, Prototyping, User Research, Wireframing, Visual Design, Usability Testing"),
            
            ("Data Engineer", "BigData Corp",
             "Build data pipelines",
             "Python, Apache Spark, Airflow, Kafka, ETL, Data Warehousing, SQL, AWS, Snowflake, dbt"),
            
            ("Blockchain Developer", "CryptoTech",
             "Develop blockchain solutions",
             "Solidity, Ethereum, Web3, Smart Contracts, JavaScript, Node.js, Cryptography, DeFi"),
            
            ("Game Developer", "GameStudio",
             "Create engaging games",
             "Unity, Unreal Engine, C#, C++, 3D Graphics, Game Physics, AI, Multiplayer, Mobile Games"),
            
            ("Systems Engineer", "Infrastructure Inc",
             "Design complex systems",
             "Linux, Windows Server, Networking, VMware, Ansible, Python, Bash, System Architecture"),
            
            ("Technical Writer", "DocTeam",
             "Write technical documentation",
             "Technical Writing, API Documentation, Markdown, Git, Python, REST APIs, SDK Documentation"),
            
            ("Business Analyst", "Consulting Group",
             "Analyze business requirements",
             "Requirements Analysis, SQL, Excel, Business Intelligence, Process Improvement, Stakeholder Management"),
            
            ("Scrum Master", "Agile Solutions",
             "Facilitate agile processes",
             "Scrum, Agile, Jira, Kanban, Sprint Planning, Team Facilitation, Retrospectives, Coaching"),
            
            ("Solutions Architect", "Enterprise Tech",
             "Design enterprise solutions",
             "System Design, AWS, Microservices, API Design, Architecture Patterns, Technical Leadership"),
            
            ("Network Engineer", "NetSystems",
             "Design and manage networks",
             "Cisco, Routing, Switching, TCP/IP, VPN, Firewall, Network Security, BGP, OSPF"),
            
            ("Embedded Systems Engineer", "Hardware Co",
             "Develop embedded software",
             "C, C++, Embedded Linux, RTOS, Microcontrollers, ARM, Python, Hardware Integration"),
            
            ("IT Support Specialist", "HelpDesk Pro",
             "Provide technical support",
             "Windows, Mac, Linux, Active Directory, Help Desk, Troubleshooting, Customer Service, Networking"),
            
            ("Research Scientist", "R&D Labs",
             "Conduct scientific research",
             "Python, Research Methodology, Machine Learning, Statistics, Publications, Data Analysis"),
            
            ("Platform Engineer", "PlatformTech",
             "Build developer platforms",
             "Kubernetes, Docker, CI/CD, Python, Go, Infrastructure as Code, Developer Tools, GitOps")
        ]
        
        created_at = datetime.utcnow().isoformat() + "Z"
        for job in jobs:
            cursor.execute("""
                INSERT INTO job_descriptions 
                (job_title, company, description, requirements, job_url, created_at)
                VALUES (?, ?, ?, ?, ?, ?)
            """, (job[0], job[1], job[2], job[3], None, created_at))
        
        conn.commit()
        conn.close()
    
    # User Authentication methods
    def create_user(self, user_id: str, email: str, password_hash: str, full_name: str) -> bool:
        """Create a new user"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            created_at = datetime.utcnow().isoformat() + "Z"
            cursor.execute("""
                INSERT INTO users (user_id, email, password_hash, full_name, created_at)
                VALUES (?, ?, ?, ?, ?)
            """, (user_id, email, password_hash, full_name, created_at))
            conn.commit()
            conn.close()
            return True
        except sqlite3.IntegrityError:
            return False
    
    def get_user_by_email(self, email: str) -> Optional[dict]:
        """Get user by email"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT user_id, email, password_hash, full_name, created_at, last_login
            FROM users WHERE email = ?
        """, (email,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                "user_id": row[0],
                "email": row[1],
                "password_hash": row[2],
                "full_name": row[3],
                "created_at": row[4],
                "last_login": row[5]
            }
        return None
    
    def update_last_login(self, email: str):
        """Update user's last login timestamp"""
        conn = self.get_connection()
        cursor = conn.cursor()
        last_login = datetime.utcnow().isoformat() + "Z"
        cursor.execute("UPDATE users SET last_login = ? WHERE email = ?", (last_login, email))
        conn.commit()
        conn.close()
    
    # User Profile methods
    def create_user_profile(self, user_id: str, profile_data: dict) -> bool:
        """Create or update user profile"""
        try:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Check if profile exists
            cursor.execute("SELECT user_id FROM user_profile WHERE user_id = ?", (user_id,))
            exists = cursor.fetchone()
            
            created_at = datetime.utcnow().isoformat() + "Z"
            
            # Insert new profile (all new fields)
            cursor.execute("""
                INSERT OR REPLACE INTO user_profile (
                    user_id, hear_about_us, country, first_name, last_name,
                    address, address2, city, state, zip_code,
                    phone_type, country_code, phone, phone_ext,
                    work_experience, highest_education, university, graduation_year, major,
                    languages, skills, linkedin_url, portfolio_url,
                    sponsorship_required, contractual_restrictions, previously_employed, conflict_of_interest,
                    current_degree, remain_enrolled, years_of_experience, availability, expected_salary,
                    ethnicity, race, gender, hispanic_latino, veteran_status,
                    preferred_language, disability_name, employee_id, disability_date, disability_status,
                    profile_completed, created_at, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?)
            """, (
                user_id,
                profile_data.get('hear_about_us'),
                profile_data.get('country'),
                profile_data.get('first_name'),
                profile_data.get('last_name'),
                profile_data.get('address'),
                profile_data.get('address2'),
                profile_data.get('city'),
                profile_data.get('state'),
                profile_data.get('zip_code'),
                profile_data.get('phone_type'),
                profile_data.get('country_code'),
                profile_data.get('phone'),
                profile_data.get('phone_ext'),
                profile_data.get('work_experience'),
                profile_data.get('highest_education'),
                profile_data.get('university'),
                profile_data.get('graduation_year'),
                profile_data.get('major'),
                profile_data.get('languages'),
                profile_data.get('skills'),
                profile_data.get('linkedin_url'),
                profile_data.get('portfolio_url'),
                profile_data.get('sponsorship_required'),
                profile_data.get('contractual_restrictions'),
                profile_data.get('previously_employed'),
                profile_data.get('conflict_of_interest'),
                profile_data.get('current_degree'),
                profile_data.get('remain_enrolled'),
                profile_data.get('years_of_experience'),
                profile_data.get('availability'),
                profile_data.get('expected_salary'),
                profile_data.get('ethnicity'),
                profile_data.get('race'),
                profile_data.get('gender'),
                profile_data.get('hispanic_latino'),
                profile_data.get('veteran_status'),
                profile_data.get('preferred_language'),
                profile_data.get('disability_name'),
                profile_data.get('employee_id'),
                profile_data.get('disability_date'),
                profile_data.get('disability_status'),
                created_at,
                created_at if not exists else None
            ))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Error creating/updating profile: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def get_user_profile(self, user_id: str) -> Optional[dict]:
        """Get user profile by user_id"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT * FROM user_profile WHERE user_id = ?
        """, (user_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if row:
            return {
                "user_id": row[1],
                "phone": row[2],
                "address": row[3],
                "city": row[4],
                "state": row[5],
                "zip_code": row[6],
                "country": row[7],
                "linkedin_url": row[8],
                "portfolio_url": row[9],
                "work_authorization": row[10],
                "visa_status": row[11],
                "willing_to_relocate": row[12],
                "expected_salary": row[13],
                "years_of_experience": row[14],
                "highest_education": row[15],
                "university": row[16],
                "graduation_year": row[17],
                "major": row[18],
                "current_job_title": row[19],
                "current_company": row[20],
                "skills": row[21],
                "certifications": row[22],
                "languages": row[23],
                "availability": row[24],
                "profile_completed": row[25],
                "created_at": row[26],
                "updated_at": row[27]
            }
        return None
    
    def is_profile_completed(self, user_id: str) -> bool:
        """Check if user has completed their profile"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT profile_completed FROM user_profile WHERE user_id = ?
        """, (user_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        return row is not None and row[0] == 1

