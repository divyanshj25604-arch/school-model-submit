import os
import urllib.request, json, time

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}

tasks = [
    {
        "name": "Hit Counter for GET /visit",
        "pgh": "4oisryu7a5mf",
        "files": {
            "src/index.js": """const express = require('express');
const app = express();

let count = 0;

app.get('/visit', (req, res) => {
    count++;
    res.setHeader('Content-Type', 'application/json');
    res.status(200).json({ count });
});

app.use((req, res) => {
    res.status(404).json({ message: 'Not Found' });
});

if (require.main === module) {
    app.listen(3000, () => console.log('Server running on port 3000'));
}

module.exports = app;
"""
        }
    },
    {
        "name": "Dynamic Route Calculator",
        "pgh": "1q7f85mmwbr9",
        "files": {
            "index.js": """const express = require('express');
const app = express();

app.get('/calculate/:operation/:a/:b', (req, res) => {
    const { operation, a, b } = req.params;
    const numA = Number(a);
    const numB = Number(b);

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
    } else {
        return res.status(400).json({ error: 'Invalid operation specified.' });
    }

    return res.status(200).json({ result });
});

if (require.main === module) {
    app.listen(3000, () => console.log('Server running on port 3000'));
}

module.exports = app;
""",
            "src/index.js": """const express = require('express');
const app = express();

app.get('/calculate/:operation/:a/:b', (req, res) => {
    const { operation, a, b } = req.params;
    const numA = Number(a);
    const numB = Number(b);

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
    } else {
        return res.status(400).json({ error: 'Invalid operation specified.' });
    }

    return res.status(200).json({ result });
});

if (require.main === module) {
    app.listen(3000, () => console.log('Server running on port 3000'));
}

module.exports = app;
"""
        }
    },
    {
        "name": "The Canteen Analytics API",
        "pgh": "60ed0isrbe2d",
        "files": {
            "src/index.js": """const http = require('http');
const fs = require('fs');
const path = require('path');

const server = http.createServer((req, res) => {
    let filePath = path.join(__dirname, 'orders.txt');
    if (!fs.existsSync(filePath)) {
        filePath = path.join(__dirname, '..', 'orders.txt');
    }
    
    fs.readFile(filePath, 'utf-8', (err, data) => {
        let count = 0;
        if (!err && data) {
            count = data.trim().split(/\\r?\\n/).filter(line => line.trim().length > 0).length;
        }
        res.writeHead(200, { 'Content-Type': 'application/json' });
        res.end(JSON.stringify({ totalOrders: count }));
    });
});

if (require.main === module) {
    server.listen(3000);
}

module.exports = server;
"""
        }
    }
]

for t in tasks:
    name = t["name"]
    pgh = t["pgh"]
    files = t["files"]
    print(f"\nProcessing {name} ({pgh})...")

    pg_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/"
    with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
        pg = json.load(resp)
        gl_id = pg.get('git_lab_project_id')
        gl_tok = pg.get('access_token')

    tree_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/tree?recursive=true"
    with urllib.request.urlopen(urllib.request.Request(tree_url, headers={'PRIVATE-TOKEN': gl_tok})) as resp:
        tree = json.load(resp)
    existing_paths = set(f['path'] for f in tree)

    actions = []
    for path_str, content in files.items():
        act = 'update' if path_str in existing_paths else 'create'
        actions.append({'action': act, 'file_path': path_str, 'content': content})

    commit_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits"
    payload = json.dumps({'branch': 'main', 'commit_message': f'Solve {name}', 'actions': actions}).encode('utf-8')
    req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_tok, 'Content-Type': 'application/json'}, method='POST')
    with urllib.request.urlopen(req_c):
        print(f"Committed {len(actions)} files!")

    patch_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true"
    req_p = urllib.request.Request(patch_url, data=b'{}', headers={'Authorization': f'Bearer {NS_TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method='PATCH')
    with urllib.request.urlopen(req_p):
        print("Triggered build!")
    time.sleep(2)
