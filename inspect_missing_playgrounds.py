import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

with open("unsolved_clbqs5nn2v57.json") as f:
    unsolved = json.load(f)

# Let's inspect the remaining unsolved in AP - D
print(f"Total remaining unsolved in AP - D: {len(unsolved)}")
for u in unsolved[:20]:
    print(f"- {u['asg_title'][:35]} | {u['q_title']} ({u['q_hash']})")

