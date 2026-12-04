import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

cid = 'b2dw0kdg00ss'
asgs = []
offset = 0
limit = 50
while True:
    url = f'https://my.newtonschool.co/api/v2/course/h/{cid}/assignment/all/?limit={limit}&offset={offset}'
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode())
        results = data.get('results', [])
        asgs.extend(results)
        if not data.get('next'):
            break
        offset += limit

print(f"Total assignments in DE - E: {len(asgs)}")
for a in asgs:
    qs = a.get('assignment_questions', [])
    tot = len(qs)
    sol = sum(1 for q in qs if q.get('attempt_status') == 3 or (q.get('earned_points', 0) >= q.get('earnable_points', 1) and q.get('earnable_points', 1) > 0))
    print(f"ASG {a.get('hash')}: {a.get('title')[:60]} -> {sol}/{tot}")
