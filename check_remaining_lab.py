import os
import json, urllib.request

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}"}

with open("unsolved_03tas891y9kp.json") as f:
    unsolved = json.load(f)

for u in unsolved:
    t = u["q_title"]
    asg = u["asg_hash"]
    qh = u["q_hash"]
    if t in ["Common Students in Two Clubs", "Multi-Clause: Scalar SELECT and Correlated WHERE"]:
        url = f"https://my.newtonschool.co/api/v1/course/h/03tas891y9kp/assignment/h/{asg}/question/h/{qh}/details/"
        with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
            d = json.load(resp)
            print(t, "-> pgh:", d.get("hash"))

