import os
import urllib.request, json, time

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}
CID = "iwifu91eaccy"

# First find all unsolved questions in DE - D
url = f"https://my.newtonschool.co/api/v1/course/h/{CID}/assignment/?course_user_details=true"
req = urllib.request.Request(url, headers=HEADERS)
with urllib.request.urlopen(req) as resp:
    assignments = json.load(resp)

unsolved = []
for asg in assignments:
    asg_h = asg.get("hash")
    for q in asg.get("assignment_question", []):
        mp = q.get("assignment_course_user_question_mapping") or {}
        passed = mp.get("all_test_case_passed") or False
        if not passed:
            unsolved.append({
                "asg_hash": asg_h,
                "q_hash": q.get("hash"),
                "title": q.get("title"),
                "q_type": q.get("question_type")
            })

print(f"Total unsolved in DE - D: {len(unsolved)}")
for u in unsolved:
    print(f"- {u['title']} ({u['q_hash']})")

