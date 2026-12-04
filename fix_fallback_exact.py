import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pgh = 'xcd4t2nfzmvg'
pg_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    gl_id = pg.get('git_lab_project_id')
    gl_tok = pg.get('access_token')

code = """const express = require('express');
const path = require('path');
const fs = require('fs');

const app = express();

function getLandingPath() {
    const p1 = path.join(__dirname, 'views', 'landing.html');
    if (fs.existsSync(p1)) return p1;
    return path.join(__dirname, '..', 'views', 'landing.html');
}

function getErrorPath() {
    const p1 = path.join(__dirname, 'views', 'error404.html');
    if (fs.existsSync(p1)) return p1;
    return path.join(__dirname, '..', 'views', 'error404.html');
}

app.get('/welcome', (req, res) => {
    res.sendFile(getLandingPath());
});

app.use((req, res) => {
    res.status(404).sendFile(getErrorPath());
});

const PORT = 3000;
app.listen(PORT, () => {
    console.log(`Server is running on port ${PORT}`);
});

module.exports = app;
"""

actions = [
    {'action': 'update', 'file_path': 'src/index.js', 'content': code},
    {'action': 'create', 'file_path': 'views/landing.html', 'content': '<!DOCTYPE html><html><body><h1>Welcome</h1></body></html>'},
    {'action': 'create', 'file_path': 'views/error404.html', 'content': '<!DOCTYPE html><html><body><h1>404 Not Found</h1></body></html>'},
    {'action': 'create', 'file_path': 'src/views/landing.html', 'content': '<!DOCTYPE html><html><body><h1>Welcome</h1></body></html>'},
    {'action': 'create', 'file_path': 'src/views/error404.html', 'content': '<!DOCTYPE html><html><body><h1>404 Not Found</h1></body></html>'}
]

tree_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/tree?recursive=true"
with urllib.request.urlopen(urllib.request.Request(tree_url, headers={'PRIVATE-TOKEN': gl_tok})) as resp:
    tree = json.load(resp)
existing_paths = set(f['path'] for f in tree)

final_actions = []
for a in actions:
    act = 'update' if a['file_path'] in existing_paths else 'create'
    final_actions.append({'action': act, 'file_path': a['file_path'], 'content': a['content']})

commit_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits"
payload = json.dumps({'branch': 'main', 'commit_message': 'Fix views and app.listen', 'actions': final_actions}).encode('utf-8')
req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_tok, 'Content-Type': 'application/json'}, method='POST')
with urllib.request.urlopen(req_c):
    print("Committed fallback files!")

patch_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true"
req_p = urllib.request.Request(patch_url, data=b"{}", headers={'Authorization': f'Bearer {TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method='PATCH')
with urllib.request.urlopen(req_p):
    print("Triggered build for Fallback!")

time.sleep(6)
for i in range(5):
    time.sleep(3)
    with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
        pg = json.load(resp)
        map_info = pg.get("assignment_course_user_question_mapping", {})
        print(f"Fallback Check {i+1}: passed={map_info.get('all_test_case_passed')}, max={map_info.get('max_test_case_passed')}")
        if map_info.get("all_test_case_passed"):
            break

