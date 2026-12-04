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

    tree_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/tree?recursive=true&per_page=100'
    req_t = urllib.request.Request(tree_url, headers={'PRIVATE-TOKEN': gl_token})
    with urllib.request.urlopen(req_t) as tresp:
        tree = json.load(tresp)
        paths = [x['path'] for x in tree]
        print(f"=== {pgh} files ===")
        for p in paths:
            print(" ", p)
