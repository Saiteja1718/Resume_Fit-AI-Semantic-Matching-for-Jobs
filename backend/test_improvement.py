from model import score_resume_vs_jd
from improver import synthesize_resume_text

# Test resume
base_resume = """
John Doe
Software Engineer
Experience with Python programming and web development.
Built web applications using Flask framework.
"""

# Test job description
jd = """
Senior Python Developer at Tech Corp
Requirements: Python, FastAPI, Django, PostgreSQL, AWS, Docker, Kubernetes, REST APIs, Microservices, CI/CD
Build scalable backend systems with modern cloud technologies.
"""

print("Testing Resume Improvement:\n")
print("="*60)

# Score original resume
original_score, missing_keywords = score_resume_vs_jd(base_resume, jd)
print(f"Original Score: {original_score}%")
print(f"Missing Keywords ({len(missing_keywords)}): {missing_keywords[:10]}")
print()

# Generate improved resume
improved_resume = synthesize_resume_text(base_resume, missing_keywords)
print("Improved Resume Length:", len(improved_resume), "chars (original:", len(base_resume), "chars)")
print()

# Score improved resume
new_score, new_missing = score_resume_vs_jd(improved_resume, jd)
print(f"Improved Score: {new_score}%")
print(f"Score Increase: +{new_score - original_score}%")
print(f"Remaining Missing Keywords: {len(new_missing)}")
print()

# Show improvement percentage
improvement_pct = ((new_score - original_score) / original_score) * 100 if original_score > 0 else 0
print(f"Improvement: {improvement_pct:.1f}% increase")
print()

if new_score > original_score:
    print("✅ SUCCESS: Resume score improved!")
else:
    print("❌ ISSUE: Resume score did not improve")
