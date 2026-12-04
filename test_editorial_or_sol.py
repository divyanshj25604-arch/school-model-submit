import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

pgh = "nl982nq6u5zv"
pg_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/"
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    print("editorial:", pg.get("assignment_question_editorial"))
    print("can_view_solution:", pg.get("can_view_solution"))

# Also check testcase / test-cases endpoint on coding playground:
endpoints = [
    f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/testcase/",
    f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/testcases/",
    f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/assignment_question/",
    f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/description/",
]
for ep in endpoints:
    try:
        with urllib.request.urlopen(urllib.request.Request(ep, headers=HEADERS)) as resp:
            print(f"200: {ep} -> {resp.read()[:200]}")
    except Exception as e:
        print(f"ERR: {ep} -> {e}")

