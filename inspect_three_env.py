import os
import urllib.request, json, urllib.parse

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pghs = ['kyn88w8iknk2', 'i9b4cciw57j6', 'zcilp8oyglmd']

for pgh in pghs:
    url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req) as resp:
        pg = json.loads(resp.read().decode())
        gl_id = pg.get('git_lab_project_id')
        gl_token = pg.get('access_token')

    for fname in ['.env', 'README.md', 'prisma/migrations/20261122150000_init/migration.sql']:
        encoded_path = urllib.parse.quote(fname, safe='')
        f_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/files/{encoded_path}/raw?ref=main'
        req_f = urllib.request.Request(f_url, headers={'PRIVATE-TOKEN': gl_token})
        try:
            with urllib.request.urlopen(req_f) as fresp:
                print(f"=== {pgh} {fname} ===")
                print(fresp.read().decode('utf-8'))
        except Exception:
            pass
