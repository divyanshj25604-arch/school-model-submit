import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}
CID = "xvm61g7z7ayt"

asg_h = "1pc28ht09sbx"
qh = "27j5g994pd1j"

url = f"https://my.newtonschool.co/api/v1/course/h/{CID}/assignment/h/{asg_h}/question/h/{qh}/details/"
with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
    d = json.load(resp)
    pgh = d.get("hash")
    aq = d.get("assignment_question", {})
    print("pgh:", pgh)
    print("description:", d.get("description", "")[:200])

# Submit text to subjective playground:
# PATCH /api/v1/playground/subjective/h/{pgh}/
sub_url = f"https://my.newtonschool.co/api/v1/playground/subjective/h/{pgh}/"
payload = json.dumps({"text_field": "In Node.js, the poll phase executes I/O related callbacks."}).encode()
req = urllib.request.Request(sub_url, data=payload, headers=HEADERS, method="PATCH")
with urllib.request.urlopen(req) as resp:
    res = json.load(resp)
    print("Subjective PATCH status:", resp.status)
    print("Mapping:", res.get("assignment_course_user_question_mapping"))

