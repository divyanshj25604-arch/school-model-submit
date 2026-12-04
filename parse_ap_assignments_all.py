import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

# Let's inspect the remaining unsolved questions in AP - D and AP Lab 2 - D
with open("unsolved_clbqs5nn2v57.json") as f:
    ap_unsolved = json.load(f)

print(f"Total remaining unsolved in AP - D: {len(ap_unsolved)}")

# Check question types for AP - D remaining
q_types = {}
for u in ap_unsolved[:25]:
    asg_h = u['asg_hash']
    qh = u['q_hash']
    title = u['q_title']
    url = f"https://my.newtonschool.co/api/v1/course/h/clbqs5nn2v57/assignment/h/{asg_h}/question/h/{qh}/details/"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
            d = json.load(resp)
            t = d.get('type')
            q_types[t] = q_types.get(t, 0) + 1
            print(f"- [{t}] {title} ({qh})")
    except Exception as e:
        print(f"Error {title}: {e}")

print("Types summary (first 25):", q_types)

