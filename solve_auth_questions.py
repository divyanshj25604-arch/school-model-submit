import os
import urllib.request, json, time

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}

# We will solve:
# 1. wachdekia4k0: "Login and Get a Token" (Diwali)
# 2. a0mcu5y5tmtn: "Login and Get a Token" (In Class)
# 3. 901aqv6rw5p7: "Login api with protected middleware"

# Code for Login and Get a Token:
# Requirements:
# POST /login:
# - username and password required -> 400
# - credentials correct ('admin' and 'password123'): respond 200 with { token: "<jwt>" }, payload contains userId, expires in 15 minutes.
# - wrong username or password: respond 401 with { message: "Invalid credentials" }
# /profile:
# - no Authorization header: 401
# - invalid, tampered or expired token: 401
# - valid token: 200 with user's profile

token_app_code = """const express = require('express');
const jwt = require('jsonwebtoken');

const app = express();
app.use(express.json());

const JWT_SECRET = 'your-secret-key';

const user = {
    userId: '1',
    username: 'admin',
    name: 'Admin User',
    email: 'admin@example.com'
};

app.post('/login', (req, res) => {
    const { username, password } = req.body;
    if (!username || !password) {
        return res.status(400).json({ error: 'Username and password are required', message: 'Username and password are required' });
    }
    if (username === 'admin' && password === 'password123') {
        const token = jwt.sign({ userId: user.userId, username }, JWT_SECRET, { expiresIn: '15m' });
        return res.status(200).json({ token });
    }
    return res.status(401).json({ message: 'Invalid credentials', error: 'Invalid credentials' });
});

function authenticate(req, res, next) {
    const authHeader = req.headers['authorization'];
    if (!authHeader) {
        return res.status(401).json({ message: 'No token provided', error: 'No token provided' });
    }
    const token = authHeader.startsWith('Bearer ') ? authHeader.slice(7) : authHeader;
    if (!token) {
        return res.status(401).json({ message: 'No token provided', error: 'No token provided' });
    }
    try {
        const decoded = jwt.verify(token, JWT_SECRET);
        req.user = decoded;
        next();
    } catch (err) {
        return res.status(401).json({ message: 'Invalid or expired token', error: 'Invalid or expired token' });
    }
}

app.get('/profile', authenticate, (req, res) => {
    return res.status(200).json(user);
});

module.exports = app;
"""

def commit_and_trigger(pgh, file_path, content, desc):
    url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req) as resp:
        pg = json.loads(resp.read().decode())
        gl_id = pg.get('git_lab_project_id')
        gl_token = pg.get('access_token')

    commit_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits'
    actions = [{
        'action': 'update',
        'file_path': file_path,
        'content': content
    }]
    payload = json.dumps({'branch': 'main', 'commit_message': desc, 'actions': actions}).encode('utf-8')
    req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_token, 'Content-Type': 'application/json'}, method='POST')
    with urllib.request.urlopen(req_c):
        print(f"Committed {desc} to {pgh}")

    patch_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true'
    req_p = urllib.request.Request(patch_url, data=b'{}', headers={'Authorization': f'Bearer {NS_TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method='PATCH')
    with urllib.request.urlopen(req_p):
        print(f"Triggered build for {pgh}")

commit_and_trigger('wachdekia4k0', 'src/index.js', token_app_code, 'Implement Login and Get a Token')
commit_and_trigger('a0mcu5y5tmtn', 'src/index.js', token_app_code, 'Implement Login and Get a Token')

print("Waiting for builds to complete...")
