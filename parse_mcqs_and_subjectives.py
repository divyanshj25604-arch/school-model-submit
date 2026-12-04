import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

courses = [
    ("DE - D", "iwifu91eaccy"),
    ("AP - D", "clbqs5nn2v57"),
    ("AP Lab 2 - D", "xvm61g7z7ayt")
]

for cname, cid in courses:
    with open(f"unsolved_{cid}.json") as f:
        unsolved = json.load(f)
    print(f"\n=== Unsolved breakdown for {cname} ({len(unsolved)}) ===")
    by_type = {}
    for u in unsolved:
        asg_h = u['asg_hash']
        qh = u['q_hash']
        url = f"https://my.newtonschool.co/api/v1/course/h/{cid}/assignment/h/{asg_h}/question/h/{qh}/details/"
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
                d = json.load(resp)
                t = d.get('type')
                by_type[t] = by_type.get(t, 0) + 1
        except Exception:
            by_type['error'] = by_type.get('error', 0) + 1
    print("Types:", by_type)

