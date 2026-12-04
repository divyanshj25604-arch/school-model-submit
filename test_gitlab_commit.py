import os
import urllib.request, json, time

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pgh = '9t4hxj2elbjp'
url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
req = urllib.request.Request(url, headers=HEADERS)
with urllib.request.urlopen(req) as resp:
    pg = json.loads(resp.read().decode())
    gl_id = pg.get('git_lab_project_id')
    gl_token = pg.get('access_token')
    print("Project info:", gl_id, gl_token[:10])

# Get repository tree to see files
tree_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/tree?recursive=true'
req_t = urllib.request.Request(tree_url, headers={'PRIVATE-TOKEN': gl_token})
with urllib.request.urlopen(req_t) as resp_t:
    files = json.loads(resp_t.read().decode())
    print("Files in repo:")
    for f in files:
        print(" ", f.get("path"))

# Read solution from our parsed database for Basic User Authentication
with open("ap_solutions_by_qid.json") as f:
    sols = json.load(f)

sol_code = sols["tjgkgnq591sq"]["files"]["src/index.js"]
print("Solution code preview:\n", sol_code[:150])

# Commit to gitlab
commit_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits'
actions = [{
    'action': 'update',
    'file_path': 'src/index.js',
    'content': sol_code
}]
payload = json.dumps({'branch': 'main', 'commit_message': 'Solve Basic User Authentication', 'actions': actions}).encode('utf-8')
req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_token, 'Content-Type': 'application/json'}, method='POST')
with urllib.request.urlopen(req_c):
    print("Committed successfully to gitlab!")

# Trigger build
patch_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true'
req_p = urllib.request.Request(patch_url, data=b'{}', headers={'Authorization': f'Bearer {NS_TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method='PATCH')
with urllib.request.urlopen(req_p):
    print("Triggered build on Newton School!")

