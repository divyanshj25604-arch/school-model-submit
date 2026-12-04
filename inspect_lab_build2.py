import os
import urllib.request, json

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}

asg_h = "qz6wibqcgb15"
qh = "xr99gwaygq27"
url = f"https://my.newtonschool.co/api/v1/course/h/xvm61g7z7ayt/assignment/h/{asg_h}/question/h/{qh}/details/"
with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
    d = json.load(resp)
    pgh = d.get("hash")

print("Playground hash:", pgh)
pg_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/"
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    print("Project keys:", pg.keys())
    print("build_status:", pg.get("build_status"))
    print("testcase_output:", pg.get("testcase_output"))
    print("assignment_course_user_question_mapping:", pg.get("assignment_course_user_question_mapping"))
    gl_id = pg.get("git_lab_project_id")
    gl_token = pg.get("access_token")

# Check latest commits in gitlab
commit_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits"
req_c = urllib.request.Request(commit_url, headers={'PRIVATE-TOKEN': gl_token})
with urllib.request.urlopen(req_c) as resp:
    commits = json.load(resp)
    print("Recent commits:")
    for c in commits[:3]:
        print(" -", c.get("title"), c.get("id"))

