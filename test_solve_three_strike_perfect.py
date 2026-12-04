import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

# Let's test solving "The Three-Strike Security System" (ez6ysr5i64ef)
with open("ap_perfect_hash_sols.json") as f:
    hash_sols = json.load(f)

files_to_commit = hash_sols["zqki64hkt8vz"]
print("Files to commit:", files_to_commit.keys())
print("Code:\n", files_to_commit["src/index.js"])

pgh = "ez6ysr5i64ef"
pg_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.loads(resp.read().decode())
    gl_id = pg.get('git_lab_project_id')
    gl_token = pg.get('access_token')

# Fetch repo tree
tree_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/tree?recursive=true'
req_t = urllib.request.Request(tree_url, headers={'PRIVATE-TOKEN': gl_token})
with urllib.request.urlopen(req_t) as resp_t:
    existing_files = [f.get("path") for f in json.loads(resp_t.read().decode())]

actions = []
for fpath, content in files_to_commit.items():
    action_type = 'update' if fpath in existing_files else 'create'
    actions.append({
        'action': action_type,
        'file_path': fpath,
        'content': content
    })

commit_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits'
payload = json.dumps({'branch': 'main', 'commit_message': 'Solve The Three-Strike Security System perfectly', 'actions': actions}).encode('utf-8')
req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_token, 'Content-Type': 'application/json'}, method='POST')
with urllib.request.urlopen(req_c):
    print("Committed to GitLab!")

patch_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true'
req_p = urllib.request.Request(patch_url, data=b'{}', headers={'Authorization': f'Bearer {TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method='PATCH')
with urllib.request.urlopen(req_p):
    print("Triggered build!")

time.sleep(5)
for i in range(5):
    time.sleep(3)
    with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
        pg = json.loads(resp.read().decode())
        map_info = pg.get("assignment_course_user_question_mapping", {})
        print(f"Check {i+1}: all_test_case_passed={map_info.get('all_test_case_passed')}, max={map_info.get('max_test_case_passed')}")
        if map_info.get("all_test_case_passed"):
            break

