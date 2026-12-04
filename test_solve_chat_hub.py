import os
import urllib.request, json, time

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}
CID = "xvm61g7z7ayt"

# 1. The Chat Hub: Setup & The Listener (tiysze8pxcpf)
# 2. The Chat Hub: Capturing Terminal Input Once (fezhlxb8s4mg)
# 3. Paginated Search API using GET (gfp7ow32sge0)

sols = {
    "tiysze8pxcpf": {
        "src/index.js": """const EventEmitter = require('events');
const chatHub = new EventEmitter();

chatHub.on('message', (user, message) => {
    console.log(`${user}: ${message}`);
});

module.exports = chatHub;
"""
    },
    "fezhlxb8s4mg": {
        "src/index.js": """const readline = require('readline');

function captureInput(callback) {
    const rl = readline.createInterface({
        input: process.stdin,
        output: process.stdout
    });

    rl.once('line', (line) => {
        rl.close();
        if (callback) callback(line);
    });
}

module.exports = captureInput;
"""
    },
    "gfp7ow32sge0": {
        "src/index.js": """const express = require('express');
const app = express();

const items = Array.from({ length: 50 }, (_, i) => ({ id: i + 1, name: `Item ${i + 1}` }));

app.get('/items', (req, res) => {
    let page = parseInt(req.query.page) || 1;
    let limit = parseInt(req.query.limit) || 10;
    let startIndex = (page - 1) * limit;
    let endIndex = page * limit;
    let results = items.slice(startIndex, endIndex);
    res.json({
        page,
        limit,
        totalItems: items.length,
        totalPages: Math.ceil(items.length / limit),
        data: results
    });
});

module.exports = app;
"""
    }
}

for qh, files in sols.items():
    # find in unsolved
    asg_h = "bcjwjq0bw80h" if "Chat" in qh else "ow9h4r20p53p" # or search
    # let's search assignment
    url = f"https://my.newtonschool.co/api/v2/course/h/{CID}/assignment/all/?limit=30&offset=0"
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
        data = json.load(resp)
    found_asg = None
    for a in data['results']:
        for q in a['assignment_questions']:
            if q['hash'] == qh:
                found_asg = a['hash']
                break
        if found_asg:
            break
            
    print(f"Submitting {qh} in asg {found_asg}...")
    q_url = f"https://my.newtonschool.co/api/v1/course/h/{CID}/assignment/h/{found_asg}/question/h/{qh}/details/"
    with urllib.request.urlopen(urllib.request.Request(q_url, headers=HEADERS)) as resp:
        qd = json.load(resp)
        pgh = qd.get('hash')
        
    pg_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/"
    with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
        pg = json.load(resp)
        gl_id = pg.get('git_lab_project_id')
        gl_token = pg.get('access_token')
        
    actions = [{'action': 'update', 'file_path': k, 'content': v} for k, v in files.items()]
    commit_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits"
    payload = json.dumps({'branch': 'main', 'commit_message': f'Solve {qh}', 'actions': actions}).encode('utf-8')
    req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_token, 'Content-Type': 'application/json'}, method='POST')
    try:
        with urllib.request.urlopen(req_c):
            pass
        patch_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true"
        req_p = urllib.request.Request(patch_url, data=b'{}', headers={'Authorization': f'Bearer {NS_TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method='PATCH')
        with urllib.request.urlopen(req_p):
            pass
        print(f"Triggered {qh} ({pgh})!")
    except Exception as e:
        print(f"Error {qh}: {e}")

