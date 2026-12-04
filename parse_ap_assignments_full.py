import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

for name, cid in [("AP - D", "clbqs5nn2v57"), ("AP Lab 2 - D", "xvm61g7z7ayt")]:
    asgs = []
    offset = 0
    limit = 50
    while True:
        url = f"https://my.newtonschool.co/api/v2/course/h/{cid}/assignment/all/?limit={limit}&offset={offset}"
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())
            results = data.get("results", [])
            asgs.extend(results)
            if not data.get("next"):
                break
            offset += limit

    print(f"=== {name} ({cid}): {len(asgs)} assignments ===")
    for a in asgs:
        qs = a.get("assignment_questions", [])
        solved_cnt = sum(1 for q in qs if q.get('attempt_status') == 3 or q.get('earned_points', 0) >= q.get('earnable_points', 1))
        print(f"  [{a.get('hash')}] {a.get('title')} ({solved_cnt}/{len(qs)} solved)")
        for q in qs:
            st = q.get('attempt_status')
            pts = q.get('earned_points', 0)
            print(f"     - qh: {q.get('hash')} | {q.get('question_title')} | status: {st}, pts: {pts}")

