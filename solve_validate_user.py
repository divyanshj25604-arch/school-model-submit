import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pgh = 'qnl0exjn8fa8'
pg_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    gl_id = pg.get('git_lab_project_id')
    gl_tok = pg.get('access_token')

validate_middleware_code = """function validateUser(req, res, next) {
    const { name, age, city } = req.query;

    // 1. Name validation
    if (typeof name !== 'string') {
        return res.status(400).json({ error: "Invalid name" });
    }
    const trimmedName = name.trim();
    if (trimmedName.length < 4 || !/^[A-Za-z]+$/.test(trimmedName)) {
        return res.status(400).json({ error: "Invalid name" });
    }

    // 2. Age validation
    if (age === undefined || age === null || typeof age !== 'string') {
        return res.status(400).json({ error: "Invalid age" });
    }
    const trimmedAge = age.trim();
    if (!/^[1-9][0-9]*$/.test(trimmedAge)) {
        return res.status(400).json({ error: "Invalid age" });
    }
    const numAge = parseInt(trimmedAge, 10);
    if (numAge < 18 || numAge > 100) {
        return res.status(400).json({ error: "Invalid age" });
    }

    // 3. City validation
    if (typeof city !== 'string') {
        return res.status(400).json({ error: "Invalid city" });
    }
    const trimmedCity = city.trim();
    const allowedCities = ["Mumbai", "Delhi", "Bangalore", "Kolkata"];
    if (trimmedCity.length < 4 || !allowedCities.includes(trimmedCity)) {
        return res.status(400).json({ error: "Invalid city" });
    }

    next();
}

module.exports = { validateUser };
"""

index_code = """const express = require("express");
const dotenv = require("dotenv");
const { validateUser } = require("./validateMiddleware");

const app = express();
dotenv.config();

app.get("/user", validateUser, (req, res) => {
    const { name, age, city } = req.query;
    res.status(200).json({
        message: `Welcome, ${name.trim()} from ${city.trim()}! your age is ${age.trim()}`
    });
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
    console.log(`Server running on http://localhost:${PORT}`);
});

module.exports = app;
"""

tree_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/tree?recursive=true"
with urllib.request.urlopen(urllib.request.Request(tree_url, headers={'PRIVATE-TOKEN': gl_tok})) as resp:
    tree = json.load(resp)
existing_paths = set(f['path'] for f in tree)

actions = [
    {'action': 'update' if 'src/index.js' in existing_paths else 'create', 'file_path': 'src/index.js', 'content': index_code},
    {'action': 'update' if 'src/validateMiddleware.js' in existing_paths else 'create', 'file_path': 'src/validateMiddleware.js', 'content': validate_middleware_code},
    {'action': 'update' if 'validateMiddleware.js' in existing_paths else 'create', 'file_path': 'validateMiddleware.js', 'content': validate_middleware_code}
]

commit_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits"
payload = json.dumps({'branch': 'main', 'commit_message': 'Implement validateUser middleware', 'actions': actions}).encode('utf-8')
req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_tok, 'Content-Type': 'application/json'}, method='POST')
with urllib.request.urlopen(req_c):
    print("Committed validateUser files!")

patch_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true"
req_p = urllib.request.Request(patch_url, data=b"{}", headers={'Authorization': f'Bearer {TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method='PATCH')
with urllib.request.urlopen(req_p):
    print("Triggered build for validateUser!")

