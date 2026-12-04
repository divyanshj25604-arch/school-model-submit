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
    print("pgh:", pgh)

# Check what endpoints exist for subjective:
endpoints = [
    (f"https://my.newtonschool.co/api/v1/playground/subjective/h/{pgh}/", "PATCH", json.dumps({"text_field": "poll phase executes I/O callbacks"}).encode()),
    (f"https://my.newtonschool.co/api/v1/playground/subjective/h/{pgh}/submit/", "POST", b'{}'),
    (f"https://my.newtonschool.co/api/v1/subjective/h/{pgh}/", "PATCH", json.dumps({"text_field": "poll phase"}).encode())
]

for u, method, payload in endpoints:
    req = urllib.request.Request(u, data=payload, headers=HEADERS, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            print(f"[{method}] {u} -> {resp.status}")
            data = json.load(resp)
            print("  Mapping:", data.get("assignment_course_user_question_mapping"))
    except urllib.error.HTTPError as e:
        print(f"[{method}] {u} -> {e.code}: {e.read().decode()[:150]}")
    except Exception as e:
        print(f"Error {u}: {e}")

