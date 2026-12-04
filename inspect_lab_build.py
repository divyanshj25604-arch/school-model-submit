import os
import urllib.request, json

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}

# Apply Middleware to a Specific Route
# asg_hash: 5w5e3fsl9p6e, q_hash: oj9owbt4kiok
url = "https://my.newtonschool.co/api/v1/course/h/xvm61g7z7ayt/assignment/h/5w5e3fsl9p6e/question/h/oj9owbt4kiok/details/"
with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
    d = json.load(resp)
    pgh = d.get("hash")

pg_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/"
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    print("Project keys:", pg.keys())
    print("Builds:", pg.get("builds"))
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

# Check project pipelines
pipe_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/pipelines"
req_p = urllib.request.Request(pipe_url, headers={'PRIVATE-TOKEN': gl_token})
try:
    with urllib.request.urlopen(req_p) as resp:
        pipes = json.load(resp)
        print("Pipelines:", pipes[:3])
except Exception as e:
    print("Pipeline check error:", e)

