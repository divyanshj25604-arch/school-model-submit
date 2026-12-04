import os
import urllib.request, json

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pgh = "oj9owbt4kiok"
pg_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/"
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    gl_id = pg.get("git_lab_project_id")
    gl_token = pg.get("access_token")

# Read files from GitLab
for path in ['src/index.js', 'package.json', 'README.md']:
    f_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/files/{urllib.parse.quote(path, safe='')}/raw?ref=main"
    try:
        with urllib.request.urlopen(urllib.request.Request(f_url, headers={'PRIVATE-TOKEN': gl_token})) as resp:
            content = resp.read().decode()
            print(f"=== {path} ===")
            print(content[:500])
    except Exception as e:
        print(f"Error reading {path}: {e}")

