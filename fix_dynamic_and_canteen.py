import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

# 1. Dynamic Route Calculator (1q7f85mmwbr9)
pgh_calc = '1q7f85mmwbr9'
pg_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh_calc}/'
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    gl_id = pg.get('git_lab_project_id')
    gl_tok = pg.get('access_token')

calc_code = """const express = require('express');
const app = express();

app.get('/calculate/:operation/:a/:b', (req, res) => {
    const { operation, a, b } = req.params;
    const numA = parseFloat(a);
    const numB = parseFloat(b);

    if (isNaN(numA) || isNaN(numB)) {
        return res.status(400).json({ error: 'Invalid numbers' });
    }

    if (operation === 'add') {
        return res.status(200).json({ result: numA + numB });
    } else if (operation === 'subtract') {
        return res.status(200).json({ result: numA - numB });
    } else if (operation === 'multiply') {
        return res.status(200).json({ result: numA * numB });
    } else if (operation === 'divide') {
        if (numB === 0) {
            return res.status(400).json({ error: 'Division by zero is not allowed' });
        }
        return res.status(200).json({ result: numA / numB });
    } else {
        return res.status(400).json({ error: 'Invalid operation' });
    }
});

module.exports = app;
"""

commit_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits"
payload = json.dumps({"branch": "main", "commit_message": "Fix calculator", "actions": [{"action": "update", "file_path": "src/index.js", "content": calc_code}]}).encode("utf-8")
req_c = urllib.request.Request(commit_url, data=payload, headers={"PRIVATE-TOKEN": gl_tok, "Content-Type": "application/json"}, method="POST")
with urllib.request.urlopen(req_c):
    print("Committed Dynamic Route Calculator!")

patch_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh_calc}/?create_and_run_build=true"
req_p = urllib.request.Request(patch_url, data=b"{}", headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}, method="PATCH")
with urllib.request.urlopen(req_p):
    print("Triggered build for Dynamic Route Calculator!")


# 2. The Canteen Analytics API (60ed0isrbe2d)
pgh_canteen = '60ed0isrbe2d'
pg_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh_canteen}/'
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    gl_id = pg.get('git_lab_project_id')
    gl_tok = pg.get('access_token')

canteen_code = """const http = require('http');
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

module.exports = server;
"""

commit_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits"
payload = json.dumps({"branch": "main", "commit_message": "Fix canteen", "actions": [{"action": "update", "file_path": "src/index.js", "content": canteen_code}]}).encode("utf-8")
req_c = urllib.request.Request(commit_url, data=payload, headers={"PRIVATE-TOKEN": gl_tok, "Content-Type": "application/json"}, method="POST")
with urllib.request.urlopen(req_c):
    print("Committed Canteen Analytics!")

patch_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh_canteen}/?create_and_run_build=true"
req_p = urllib.request.Request(patch_url, data=b"{}", headers={"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}, method="PATCH")
with urllib.request.urlopen(req_p):
    print("Triggered build for Canteen Analytics!")

