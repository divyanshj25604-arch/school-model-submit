import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pghs = ['l9e6a1k7novm', 'lgd7wzt5go3x']

for pgh in pghs:
    pg_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
    with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
        pg = json.load(resp)
        gl_id = pg.get('git_lab_project_id')
        gl_tok = pg.get('access_token')

    furl = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/files/src%2Findex.js/raw?ref=main"
    with urllib.request.urlopen(urllib.request.Request(furl, headers={'PRIVATE-TOKEN': gl_tok})) as resp:
        cur_code = resp.read().decode('utf-8')

    # Commit a dummy whitespace change to create a new commit!
    new_code = cur_code + "\n// test trigger\n"
    commit_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits"
    payload = json.dumps({'branch': 'main', 'commit_message': 'Trigger test build with commit', 'actions': [{'action': 'update', 'file_path': 'src/index.js', 'content': new_code}]}).encode('utf-8')
    req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_tok, 'Content-Type': 'application/json'}, method='POST')
    try:
        with urllib.request.urlopen(req_c):
            print(f"Committed new commit for {pgh}!")
    except Exception as e:
        print(f"Commit error {pgh}: {e}")

    patch_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true"
    req_p = urllib.request.Request(patch_url, data=b"{}", headers={'Authorization': f'Bearer {TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method='PATCH')
    try:
        with urllib.request.urlopen(req_p):
            print(f"Triggered build for {pgh}!")
    except Exception as e:
        print(f"Build trigger error {pgh}: {e}")
    time.sleep(1)

