import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

# Let's inspect "Create the Devices Router" (03y5z9viuyqp) in AP Revision Contest 2 Coding
url = "https://my.newtonschool.co/api/v1/course/h/xvm61g7z7ayt/assignment/h/qz6wibqcgb15/question/h/03y5z9viuyqp/details/"
with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
    qd = json.load(resp)
    pgh = qd.get("hash")
    print("pgh:", pgh)

pg_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/"
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    print("Mapping:", pg.get("assignment_course_user_question_mapping"))
    gl_id = pg.get("git_lab_project_id")
    gl_token = pg.get("access_token")

# Check commits
commit_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits"
with urllib.request.urlopen(urllib.request.Request(commit_url, headers={'PRIVATE-TOKEN': gl_token})) as cres:
    commits = json.load(cres)
    print("Latest commit in Create the Devices Router:")
    for c in commits[:3]:
        print(" -", c.get("title"), c.get("created_at"))

