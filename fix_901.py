import os
import urllib.request, json, time

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}
pgh = '901aqv6rw5p7'

url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
req = urllib.request.Request(url, headers=HEADERS)
with urllib.request.urlopen(req) as resp:
    pg = json.loads(resp.read().decode())
    gl_id = pg.get('git_lab_project_id')
    gl_token = pg.get('access_token')

fixed_index = """const express = require('express');
const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');
const { authenticateToken } = require('./middleware/validate');

const app = express();
app.use(express.json());

const JWT_SECRET = 'mysecretkey';
let users = [];

app.post('/register', async (req, res) => {
    const { email, password } = req.body;
    if (!email || !password || typeof email !== 'string' || typeof password !== 'string' || !email.trim() || !password.trim()) {
        return res.status(400).json({ message: 'Email and password required', error: 'Email and password required' });
    }
    const existingUser = users.find(u => u.email === email);
    if (existingUser) {
        return res.status(400).json({ message: 'User already exists', error: 'User already exists' });
    }
    const hashedPassword = await bcrypt.hash(password, 10);
    users.push({ email, password: hashedPassword });
    return res.status(201).json({ message: 'User registered' });
});

app.post('/login', async (req, res) => {
    const { email, password } = req.body;
    if (!email || !password || typeof email !== 'string' || typeof password !== 'string' || !email.trim() || !password.trim()) {
        return res.status(400).json({ message: 'Email and password required', error: 'Email and password required' });
    }
    const user = users.find(u => u.email === email);
    if (!user) {
        return res.status(400).json({ message: 'Invalid credentials', error: 'Invalid credentials' });
    }
    const valid = await bcrypt.compare(password, user.password);
    if (!valid) {
        return res.status(400).json({ message: 'Invalid credentials', error: 'Invalid credentials' });
    }
    const token = jwt.sign({ email: user.email }, JWT_SECRET, { expiresIn: '1h' });
    return res.status(200).json({ token });
});

app.get('/protected', authenticateToken, (req, res) => {
    return res.status(200).json({
        message: `Welcome to the protected data, ${req.user.email}!`,
        user: { email: req.user.email }
    });
});

module.exports = app;
"""

commit_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits'
actions = [{
    'action': 'update',
    'file_path': 'src/index.js',
    'content': fixed_index
}]
payload = json.dumps({'branch': 'main', 'commit_message': 'Fix registration and login validation', 'actions': actions}).encode('utf-8')
req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_token, 'Content-Type': 'application/json'}, method='POST')
with urllib.request.urlopen(req_c):
    print("Committed fixed index.js")

patch_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true'
req_p = urllib.request.Request(patch_url, data=b'{}', headers={'Authorization': f'Bearer {NS_TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method='PATCH')
with urllib.request.urlopen(req_p):
    print("Triggered build for 901aqv6rw5p7")

for i in range(10):
    time.sleep(3)
    sub_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/latest_submission/?username=vanshikarajoria14'
    req_s = urllib.request.Request(sub_url, headers={'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req_s) as resp:
            sub = json.load(resp)
            status = sub.get('build_status_text')
            print(f"Attempt {i+1}: status={status}, passing={sub.get('number_of_test_cases_passing')}/{sub.get('total_test_cases')}")
            if status == 'Success':
                print("SUCCESS 10/10!")
                break
            elif status == 'Failure':
                tcs = sub.get('test_cases', [])
                for tc in tcs:
                    if tc.get('status') == 'failed':
                        print("  Failed TC:", tc.get('title'))
    except Exception as e:
        print("Status check error:", e)
