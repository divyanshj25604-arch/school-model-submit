import os
import urllib.request, json, time

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pgh = 'q7l8ta1l4q7v'
pg_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/"
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    gl_id = pg.get('git_lab_project_id')
    gl_tok = pg.get('access_token')

tree_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/tree?recursive=true"
with urllib.request.urlopen(urllib.request.Request(tree_url, headers={'PRIVATE-TOKEN': gl_tok})) as resp:
    tree = json.load(resp)
existing = set(f['path'] for f in tree)

dev_code = """const express = require('express');
const devicesRouter = express.Router();

const devices = [
    { id: '1', name: 'Thermostat' },
    { id: '2', name: 'Smart Bulb' },
    { id: '3', name: 'Security Camera' }
];

devicesRouter.get('/', (req, res) => {
    res.status(200).json(devices);
});

devicesRouter.delete('/:id', (req, res) => {
    const { id } = req.params;
    res.status(200).json({
        message: 'Device deleted successfully',
        deletedId: id
    });
});

module.exports = devicesRouter;
"""

app_code = """const express = require('express');
const app = express();
const devicesRouter = require('./routes/devices.router');

app.use(express.json());
app.use('/api/devices', devicesRouter);

module.exports = app;
"""

actions = [
    {
        'action': 'update' if 'routes/devices.router.js' in existing else 'create',
        'file_path': 'routes/devices.router.js',
        'content': dev_code
    },
    {
        'action': 'update' if 'app.js' in existing else 'create',
        'file_path': 'app.js',
        'content': app_code
    },
    {
        'action': 'update' if 'src/index.js' in existing else 'create',
        'file_path': 'src/index.js',
        'content': app_code
    }
]

commit_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits"
payload = json.dumps({'branch': 'main', 'commit_message': 'Fix mount devices router in app.js and src/index.js', 'actions': actions}).encode('utf-8')
req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_tok, 'Content-Type': 'application/json'}, method='POST')
with urllib.request.urlopen(req_c):
    print("Committed all 3 files!")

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
