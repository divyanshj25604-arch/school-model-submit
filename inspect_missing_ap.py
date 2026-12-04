import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

with open("unsolved_clbqs5nn2v57.json") as f:
    unsolved = json.load(f)

# Group unsolved by assignment
by_asg = {}
for u in unsolved:
    asg = u['asg_title']
    by_asg[asg] = by_asg.get(asg, []) + [u['q_title']]

print("=== Unsolved Assignments in AP - D ===")
for asg, q_list in by_asg.items():
    print(f"\n{asg} ({len(q_list)}):")
    for q in q_list:
        print(f"  - {q}")

