import os
import urllib.request, json

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}

# In DE Lab 2 - D: 73/75 passed!
# Let's inspect one of the passed questions from DE Lab 2 - D!
url = "https://my.newtonschool.co/api/v2/course/h/03tas891y9kp/assignment/all/?limit=10&offset=0"
with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
    data = json.load(resp)

asg = data["results"][0]
q = asg["assignment_questions"][0]
print(f"Passed DE question: {q['question_title']} ({q['hash']})")

q_url = f"https://my.newtonschool.co/api/v1/course/h/03tas891y9kp/assignment/h/{asg['hash']}/question/h/{q['hash']}/details/"
with urllib.request.urlopen(urllib.request.Request(q_url, headers=HEADERS)) as resp:
    qd = json.load(resp)
    pgh = qd.get("hash")
    print("pgh:", pgh, "type:", qd.get("type"))

pg_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/"
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    print("Language ID:", pg.get("language_id"))
    print("Source code:\n", pg.get("source_code")[:300])
    print("assignment_course_user_question_mapping:", pg.get("assignment_course_user_question_mapping"))

