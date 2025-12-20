from model import score_resume_vs_jd
from improver import synthesize_resume_text

# Test resume with less relevant content
base_resume = """
Jane Smith
Marketing Specialist
5 years of experience in digital marketing and social media management.
Skills: Facebook Ads, Google Analytics, Content Creation, SEO
"""

# Test job description (Technical role - should score low initially)
jd = """
Senior Python Developer at Tech Corp
Requirements: Python, FastAPI, Django, PostgreSQL, AWS, Docker, Kubernetes, REST APIs, Microservices, CI/CD
Build scalable backend systems with modern cloud technologies.
"""

print("Testing Resume Improvement (Low Initial Score):\n")
print("="*60)

# Score original resume
original_score, missing_keywords = score_resume_vs_jd(base_resume, jd)
print(f"Original Score: {original_score}%")
print(f"Missing Keywords ({len(missing_keywords)}): {missing_keywords[:15]}")
print()

# Generate improved resume
improved_resume = synthesize_resume_text(base_resume, missing_keywords)

# Score improved resume
new_score, new_missing = score_resume_vs_jd(improved_resume, jd)
print(f"Improved Score: {new_score}%")
print(f"Score Increase: +{new_score - original_score:.2f}%")
print()

# Show improvement percentage
improvement_pct = ((new_score - original_score) / original_score) * 100 if original_score > 0 else 0
print(f"Relative Improvement: {improvement_pct:.1f}%")
print()

if new_score >= 75:
    print(f"✅ SUCCESS: Score improved from {original_score}% to {new_score}% (now above 75% threshold!)")
elif new_score > original_score:
    print(f"✅ IMPROVED: Score increased by {new_score - original_score:.2f}%")
else:
    print("❌ ISSUE: Resume score did not improve")
