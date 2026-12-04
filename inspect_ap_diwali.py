import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

# Let's inspect "AP Diwali Break Practice Questions" in AP - D
# Find assignment
url = "https://my.newtonschool.co/api/v2/course/h/clbqs5nn2v57/assignment/all/?limit=20&offset=0"
with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
    data = json.load(resp)

for asg in data['results']:
    if "diwali" in asg['title'].lower():
        print(f"Assignment: {asg['title']} ({asg['hash']})")
        for q in asg['assignment_questions']:
            print(f" - {q['question_title']} ({q['hash']}): attempt_status={q.get('attempt_status')}, earned={q.get('earned_points')}")

