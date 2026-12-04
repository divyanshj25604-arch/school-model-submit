import os
import urllib.request, json, urllib.parse

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

for pgh in ['kyn88w8iknk2', 'i9b4cciw57j6', 'zcilp8oyglmd']:
    url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req) as resp:
        pg = json.loads(resp.read().decode())
        gl_id = pg.get('git_lab_project_id')
        gl_token = pg.get('access_token')

    f_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/files/src%2Findex.js/raw?ref=main'
    req_f = urllib.request.Request(f_url, headers={'PRIVATE-TOKEN': gl_token})
    try:
        with urllib.request.urlopen(req_f) as fresp:
            print(f"=== {pgh} src/index.js ===")
            print(fresp.read().decode('utf-8'))
    except Exception as e:
        print(f"Error {pgh}: {e}")

