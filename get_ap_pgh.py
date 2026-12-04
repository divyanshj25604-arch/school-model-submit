import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}"}

# Check assignment details directly
url = "https://my.newtonschool.co/api/v1/course/h/clbqs5nn2v57/assignment/h/9zhrkkfkffnh/details/"
try:
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
        d = json.load(resp)
        print("Assignment details:", list(d.keys()))
        for q in d.get("assignment_questions", []):
            print("Question:", q.get("hash"), q.get("question_title"), "PGH:", q.get("playground_hash") or q.get("hash"))
except Exception as e:
    print("Err:", e)

