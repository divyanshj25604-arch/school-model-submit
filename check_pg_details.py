import os
import urllib.request, json

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}

# Let's inspect "Find Books in MongoDB"
# asg_hash: qyryd4oxvdao, q_hash: fs00eo387lzm
url = "https://my.newtonschool.co/api/v1/course/h/iwifu91eaccy/assignment/h/qyryd4oxvdao/question/h/fs00eo387lzm/details/"
req = urllib.request.Request(url, headers=HEADERS)
with urllib.request.urlopen(req) as resp:
    d = json.load(resp)
    print("Question details keys:", d.keys())
    print("Hash:", d.get("hash"))
    print("Language ID:", d.get("language_id"))
    print("Title:", d.get("title"))
    print("Description:", d.get("body")[:500] if d.get("body") else None)

pgh = d.get("hash")
pg_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/"
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    print("Playground keys:", pg.keys())
    print("Source code:", pg.get("source_code"))
    print("all_test_case_passed:", pg.get("all_test_case_passed"))
    print("test_cases:", pg.get("test_cases"))
    print("testcase_output:", pg.get("testcase_output"))
    print("compiler_output:", pg.get("compiler_output"))
    print("user_output:", pg.get("user_output"))

