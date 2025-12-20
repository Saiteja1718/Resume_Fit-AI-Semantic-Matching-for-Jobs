from database import Database
from pathlib import Path

db = Database(Path('storage/jobai.db'))
resumes = db.get_uploaded_resumes()
print('Uploaded resumes:')
for r in resumes:
    print(f"  {r['resume_id']}: {r['filename']}")
print(f'\nTotal: {len(resumes)} resumes')
