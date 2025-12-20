import requests
import json

# Test auto_analyze endpoint
resume_id = "b4e40408-ac77-435f-b6da-18c235a85c59"
url = "http://127.0.0.1:8000/auto_analyze"

print(f"Testing auto_analyze with resume_id: {resume_id}")
print(f"URL: {url}")

try:
    response = requests.post(
        url,
        json={"resume_id": resume_id},
        headers={"Content-Type": "application/json"}
    )
    
    print(f"\nStatus Code: {response.status_code}")
    
    if response.status_code == 200:
        data = response.json()
        print("\n✅ SUCCESS!")
        print(f"Total jobs analyzed: {data.get('total_jobs_analyzed')}")
        print(f"Auto-applied: {len(data.get('auto_applied', []))}")
        print(f"To improve: {len(data.get('to_improve', []))}")
        print(f"Recommendations only: {len(data.get('recommendations_only', []))}")
    else:
        print("\n❌ ERROR!")
        print(f"Response: {response.text}")
        
except Exception as e:
    print(f"\n❌ EXCEPTION: {e}")
    import traceback
    traceback.print_exc()
