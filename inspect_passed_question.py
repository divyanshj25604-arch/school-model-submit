import os
import urllib.request, json

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}

# Let's inspect a question in AP - D or AP Lab that PASSED!
# In check_ansh_status: AP - D had 25 passed questions!
url = "https://my.newtonschool.co/api/v2/course/h/clbqs5nn2v57/assignment/all/?limit=20&offset=0"
with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
    data = json.load(resp)

passed_q = None
for asg in data.get("results", []):
    for q in asg.get("assignment_questions", []):
        if q.get("attempt_status") == 3 or q.get("earned_points", 0) > 0:
            passed_q = (asg, q)
            break
    if passed_q:
        break

if passed_q:
    asg, q = passed_q
    print(f"Found passed question: {q.get('question_title')} ({q.get('hash')}) in {asg.get('title')}")
    # get question details
    q_url = f"https://my.newtonschool.co/api/v1/course/h/clbqs5nn2v57/assignment/h/{asg.get('hash')}/question/h/{q.get('hash')}/details/"
    with urllib.request.urlopen(urllib.request.Request(q_url, headers=HEADERS)) as resp:
        qd = json.load(resp)
        pgh = qd.get("hash")
        qtype = qd.get("type")
        print(f"pgh: {pgh}, type: {qtype}")
        
    if qtype == "newton-box":
        pg_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/"
        with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
            pg = json.load(resp)
            print("assignment_course_user_question_mapping:", pg.get("assignment_course_user_question_mapping"))
            gl_id = pg.get("git_lab_project_id")
            gl_token = pg.get("access_token")
            commit_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits"
            with urllib.request.urlopen(urllib.request.Request(commit_url, headers={'PRIVATE-TOKEN': gl_token})) as resp_c:
                print("Passed question commits:", json.load(resp_c)[:3])
else:
    print("No passed question found in first 20 asgs")

