import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

# In AP Lab 2 - D:
# [Express Router, REST API(s)...] Courses CRUD Router – Read All Courses (zzbq5d6cd3vq)
# Let's inspect its playground!
asg_h = "0n73e7215f6p" # or search asg
# Find the exact asg_h for zzbq5d6cd3vq
url = "https://my.newtonschool.co/api/v2/course/h/xvm61g7z7ayt/assignment/all/?limit=20&offset=0"
with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
    data = json.load(resp)

for asg in data.get("results", []):
    for q in asg.get("assignment_questions", []):
        if q.get("hash") == "zzbq5d6cd3vq":
            print("Found asg:", asg.get("title"), asg.get("hash"))
            q_url = f"https://my.newtonschool.co/api/v1/course/h/xvm61g7z7ayt/assignment/h/{asg.get('hash')}/question/h/zzbq5d6cd3vq/details/"
            with urllib.request.urlopen(urllib.request.Request(q_url, headers=HEADERS)) as qresp:
                qd = json.load(qresp)
                pgh = qd.get("hash")
                print("pgh:", pgh, "type:", qd.get("type"))
                
                pg_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/"
                with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as pg_resp:
                    pg = json.load(pg_resp)
                    print("assignment_course_user_question_mapping:", pg.get("assignment_course_user_question_mapping"))
                    gl_id = pg.get("git_lab_project_id")
                    gl_token = pg.get("access_token")
                    
                    commit_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits"
                    with urllib.request.urlopen(urllib.request.Request(commit_url, headers={'PRIVATE-TOKEN': gl_token})) as cres:
                        commits = json.load(cres)
                        print("Commits in passed AP Lab question:")
                        for c in commits[:3]:
                            print(" -", c.get("title"), c.get("created_at"))

