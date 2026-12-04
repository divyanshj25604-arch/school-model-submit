import os
import urllib.request, json

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}

asg_h = "qz6wibqcgb15"
qh = "xr99gwaygq27" # Apply Middleware to a Specific Route
url = f"https://my.newtonschool.co/api/v1/course/h/xvm61g7z7ayt/assignment/h/{asg_h}/question/h/{qh}/details/"
with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
    d = json.load(resp)
    pgh = d.get("hash")

pg_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/"
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    gl_id = pg.get("git_lab_project_id")
    gl_token = pg.get("access_token")

# Check pipelines in GitLab
pipe_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/pipelines"
try:
    with urllib.request.urlopen(urllib.request.Request(pipe_url, headers={'PRIVATE-TOKEN': gl_token})) as resp:
        pipes = json.load(resp)
        print("GitLab pipelines:", pipes)
        if pipes:
            latest_pipe_id = pipes[0]["id"]
            jobs_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/pipelines/{latest_pipe_id}/jobs"
            with urllib.request.urlopen(urllib.request.Request(jobs_url, headers={'PRIVATE-TOKEN': gl_token})) as jresp:
                jobs = json.load(jresp)
                print("Jobs:", jobs)
                if jobs:
                    log_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/jobs/{jobs[0]['id']}/trace"
                    with urllib.request.urlopen(urllib.request.Request(log_url, headers={'PRIVATE-TOKEN': gl_token})) as lresp:
                        print("Job trace:\n", lresp.read().decode()[-500:])
except Exception as e:
    print("Error:", e)

# Also check repository files committed!
tree_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/tree?recursive=true"
with urllib.request.urlopen(urllib.request.Request(tree_url, headers={'PRIVATE-TOKEN': gl_token})) as resp:
    print("Files in repo:", [f['path'] for f in json.load(resp)])

