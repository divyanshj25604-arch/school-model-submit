import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

# Let's inspect all assignments in AP - D and print each assignment's earned/attempt status count
cid = "clbqs5nn2v57"
offset = 0
limit = 50
while True:
    url = f"https://my.newtonschool.co/api/v2/course/h/{cid}/assignment/all/?limit={limit}&offset={offset}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
        data = json.load(resp)
        for a in data['results']:
            qs = a.get('assignment_questions', [])
            sol = sum(1 for q in qs if q.get('attempt_status') == 3 or q.get('earned_points', 0) > 0)
            print(f"[{sol}/{len(qs)}] {a['title'][:60]}")
        if not data.get('next'):
            break
        offset += limit

