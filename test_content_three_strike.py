import os
import urllib.request, json, urllib.parse

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

pgh = "ez6ysr5i64ef"
pg_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/"
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    gl_id = pg.get("git_lab_project_id")
    gl_token = pg.get("access_token")

f_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/files/{urllib.parse.quote('src/index.js', safe='')}/raw?ref=main"
with urllib.request.urlopen(urllib.request.Request(f_url, headers={'PRIVATE-TOKEN': gl_token})) as resp:
    print("src/index.js:")
    print(resp.read().decode())

