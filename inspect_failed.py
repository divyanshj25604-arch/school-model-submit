import os
import urllib.request, json

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}

# Check details of "GPA and department" or "New Student in SchoolDB"
url = "https://my.newtonschool.co/api/v1/course/h/iwifu91eaccy/assignment/h/8bevejfrir0r/question/h/nskz2c3vfg2z/details/"
req = urllib.request.Request(url, headers=HEADERS)
with urllib.request.urlopen(req) as resp:
    d = json.load(resp)
    print("Question:", d.get("title"))
    print("Type:", d.get("type"))
    print("Language ID:", d.get("language_id"))
    print("Playground hash:", d.get("hash"))
    print("Description snippet:", d.get("body", "")[:300])

# Also check last submission output or test cases
pgh = d.get("hash")
pg_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/"
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    print("Source code:", pg.get("source_code"))
    print("Language:", pg.get("language_id"))
    print("Last test cases:", pg.get("testcase_output"))
    print("Error:", pg.get("error"))

