import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pgh = '1q7f85mmwbr9'
pg_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    gl_id = pg.get('git_lab_project_id')
    gl_tok = pg.get('access_token')

code = """const express = require('express');
const app = express();

app.get('/calculate/:operation/:a/:b', (req, res) => {
    const { operation, a, b } = req.params;
    const numA = Number(a);
    const numB = Number(b);

    const validOps = ['add', 'subtract', 'multiply', 'divide'];
    if (!validOps.includes(operation)) {
        return res.status(400).json({ error: 'Invalid operation specified.' });
    }

    if (operation === 'divide' && numB === 0) {
        return res.status(400).json({ error: 'Division by zero is not allowed.' });
    }

    let result;
    if (operation === 'add') {
        result = numA + numB;
    } else if (operation === 'subtract') {
        result = numA - numB;
    } else if (operation === 'multiply') {
        result = numA * numB;
    } else if (operation === 'divide') {
        result = numA / numB;
    }

    return res.status(200).json({ result });
});

if (require.main === module) {
    app.listen(3000, () => console.log('Server running on port 3000'));
}

module.exports = app;
"""

tree_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/tree?recursive=true"
with urllib.request.urlopen(urllib.request.Request(tree_url, headers={'PRIVATE-TOKEN': gl_tok})) as resp:
    tree = json.load(resp)
existing_paths = set(f['path'] for f in tree)
print("Existing paths in 1q7f85mmwbr9:", existing_paths)

actions = []
for p in ['index.js', 'src/index.js']:
    act = 'update' if p in existing_paths else 'create'
    actions.append({'action': act, 'file_path': p, 'content': code})

commit_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits"
payload = json.dumps({'branch': 'main', 'commit_message': 'Exact error messages', 'actions': actions}).encode('utf-8')
req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_tok, 'Content-Type': 'application/json'}, method='POST')
with urllib.request.urlopen(req_c):
    print("Committed calculator!")

patch_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true"
req_p = urllib.request.Request(patch_url, data=b"{}", headers={'Authorization': f'Bearer {TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method='PATCH')
with urllib.request.urlopen(req_p):
    print("Triggered build!")

time.sleep(6)
for i in range(5):
    time.sleep(3)
    with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
        pg = json.load(resp)
        map_info = pg.get("assignment_course_user_question_mapping", {})
        print(f"Calc Check {i+1}: passed={map_info.get('all_test_case_passed')}, max={map_info.get('max_test_case_passed')}")
        if map_info.get("all_test_case_passed"):
            break

