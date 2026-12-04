import os
import urllib.request, json, time

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pgh = 'xcd4t2nfzmvg'
pg_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/"
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    gl_id = pg.get('git_lab_project_id')
    gl_tok = pg.get('access_token')

code = """const express = require('express');
const path = require('path');

const app = express();

app.get('/welcome', (req, res) => {
    res.sendFile(path.join(__dirname, '..', 'views', 'landing.html'));
});

app.use((req, res) => {
    res.status(404).sendFile(path.join(__dirname, '..', 'views', 'error404.html'));
});

if (require.main === module) {
    app.listen(3000);
}

module.exports = app;
"""

commit_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits"
payload = json.dumps({'branch': 'main', 'commit_message': 'Implement fallback page router', 'actions': [{'action': 'update', 'file_path': 'src/index.js', 'content': code}]}).encode('utf-8')
req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_tok, 'Content-Type': 'application/json'}, method='POST')
with urllib.request.urlopen(req_c):
    print("Committed src/index.js!")

patch_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true"
req_p = urllib.request.Request(patch_url, data=b'{}', headers={'Authorization': f'Bearer {NS_TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method='PATCH')
with urllib.request.urlopen(req_p):
    print("Triggered build!")

time.sleep(5)
for i in range(5):
    time.sleep(3)
    with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
        pg = json.load(resp)
        map_info = pg.get("assignment_course_user_question_mapping", {})
        print(f"Check {i+1}: passed={map_info.get('all_test_case_passed')}, max={map_info.get('max_test_case_passed')}")
        if map_info.get("all_test_case_passed"):
            break
