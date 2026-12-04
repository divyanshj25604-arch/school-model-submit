import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

with open('unsolved_clbqs5nn2v57.json') as f:
    unsolved = json.load(f)

for u in unsolved:
    asg = u['asg_hash']
    qh = u['q_hash']
    title = u['q_title']
    url = f"https://my.newtonschool.co/api/v1/course/h/clbqs5nn2v57/assignment/h/{asg}/question/h/{qh}/details/"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
            det = json.load(resp)
            pgh = det.get('hash')
            qtype = det.get('type')
            if qtype != 'newton-box':
                continue
            upstream = det.get('upstream_project_playground')
            print(f"=== {title} ({qh}) [pgh: {pgh}] ===")
            print(f"  upstream: {upstream}")
    except Exception as e:
        print(f"Error {title}: {e}")
