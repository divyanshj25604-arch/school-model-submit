import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}
cid = 'ua34nl30iono'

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

for a in asgs:
    for q in a.get('assignment_questions', []):
        is_s = (q.get('attempt_status') == 3) or (q.get('earned_points', 0) >= q.get('earnable_points', 1) and q.get('earnable_points', 1) > 0)
        if not is_s:
            print("ASG keys:", [k for k in a.keys() if 'id' in k or 'hash' in k or 'title' in k])
            print("ASG:", a.get('id'), a.get('hash'), a.get('title'))
            print("Q keys:", [k for k in q.keys() if 'id' in k or 'hash' in k or 'title' in k or 'type' in k])
            print("Q:", q.get('id'), q.get('hash'), q.get('title'), q.get('type'))
            print("---")
