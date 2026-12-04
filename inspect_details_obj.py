import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

# asg_hash: yl5jwhf5362h, q_hash: 7etvl33vygdk
url = "https://my.newtonschool.co/api/v1/course/h/iwifu91eaccy/assignment/h/yl5jwhf5362h/question/h/7etvl33vygdk/details/"
with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
    data = json.load(resp)
    print("Keys in details:", data.keys())
    aq = data.get("assignment_question", {})
    print("Keys in assignment_question:", aq.keys())
    q = aq.get("question", {})
    print("Keys in question:", q.keys())
    print("Question title:", q.get("title"))
    print("Question body:\n", q.get("body"))

