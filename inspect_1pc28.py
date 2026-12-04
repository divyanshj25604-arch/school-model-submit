import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}
CID = "xvm61g7z7ayt"

asg_h = "1pc28ht09sbx"
qh = "27j5g994pd1j"

url = f"https://my.newtonschool.co/api/v1/course/h/{CID}/assignment/h/{asg_h}/question/h/{qh}/details/"
with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
    d = json.load(resp)
    print("Keys in details:", d.keys())
    print("Type:", d.get("type"))
    print("Hash:", d.get("hash"))

