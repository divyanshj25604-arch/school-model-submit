import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

# Check "The Three-Strike Security System"
# Find its asg and qh in unsolved_xvm61g7z7ayt.json
with open("unsolved_xvm61g7z7ayt.json") as f:
    unsolved = json.load(f)

for u in unsolved:
    if "three-strike" in u["q_title"].lower():
        print(u)
        asg_h = u["asg_hash"]
        qh = u["q_hash"]
        q_url = f"https://my.newtonschool.co/api/v1/course/h/xvm61g7z7ayt/assignment/h/{asg_h}/question/h/{qh}/details/"
        with urllib.request.urlopen(urllib.request.Request(q_url, headers=HEADERS)) as resp:
            qd = json.load(resp)
            pgh = qd.get("hash")
        
        pg_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/"
        with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
            pg = json.load(resp)
            print("Mapping:", pg.get("assignment_course_user_question_mapping"))
            gl_id = pg.get("git_lab_project_id")
            gl_token = pg.get("access_token")
            commit_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits"
            with urllib.request.urlopen(urllib.request.Request(commit_url, headers={'PRIVATE-TOKEN': gl_token})) as cres:
                print("Latest commit:", json.load(cres)[0].get("title"))

