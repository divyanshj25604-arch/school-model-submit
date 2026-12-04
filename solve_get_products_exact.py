import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pgh = 'efjk7zm7un8d'
pg_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    gl_id = pg.get('git_lab_project_id')
    gl_tok = pg.get('access_token')

furl = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/files/src%2Findex.js/raw?ref=main"
with urllib.request.urlopen(urllib.request.Request(furl, headers={'PRIVATE-TOKEN': gl_tok})) as resp:
    orig = resp.read().decode('utf-8')
    print("=== Original src/index.js in Get Products ===")
    print(orig)

