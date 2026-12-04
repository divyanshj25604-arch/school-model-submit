import os
import urllib.request, json

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}

for name, cid in [("AP - D", "clbqs5nn2v57"), ("AP Lab 2 - D", "xvm61g7z7ayt")]:
    url = f"https://my.newtonschool.co/api/v2/course/h/{cid}/assignment/all/?limit=50&offset=0"
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
        data = json.load(resp)
    print(f"\n=== Passed in {name} ===")
    for a in data.get("results", []):
        for q in a.get("assignment_questions", []):
            if q.get("attempt_status") == 3 or q.get("earned_points", 0) > 0:
                print(f"[{a.get('title')}] {q.get('question_title')} ({q.get('hash')})")

