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

fixed_index = """const express = require("express");
const dotenv = require("dotenv");
const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');
const authenticateToken = require('./middleware/validate'); 

dotenv.config();

const app = express();

const PORT = process.env.PORT || 3000;

const JWT_SECRET = 'mysecretkey';

app.use(express.json());

const users = []; 

// User Login
app.post('/login', async (req, res) => {
    const { email, password } = req.body;

    if (!email || !password) {
        return res.status(400).json({ message: 'Email and password required' });
    }

    const user = users.find(u => u.email === email);
    if (!user) {
        return res.status(400).json({ message: 'Invalid credentials' });
    }

    const validPassword = await bcrypt.compare(password, user.password);
    if (!validPassword) {
        return res.status(400).json({ message: 'Invalid credentials' });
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

app.post('/register', async (req, res) => {
    const { email, password } = req.body;

    if (!email || !password) {
        return res.status(400).json({ message: 'Email and password are required' });
    }

    if (users.find(u => u.email === email)) {
        return res.status(409).json({ message: 'User already exists' });
    }

    try {
        const hashedPassword = await bcrypt.hash(password, 10);
        users.push({ email, password: hashedPassword });
        return res.status(201).json({ message: 'User registered successfully' });
    } catch (error) {
        return res.status(500).json({ message: 'Server error during registration' });
    }
});

app.listen(PORT, () => {
    console.log(`Server running on http://localhost:${PORT}`);
});

module.exports = app;
"""

fixed_validate = """const jwt = require('jsonwebtoken');

const JWT_SECRET = 'mysecretkey'; 

function authenticateToken(req, res, next) {
    const authHeader = req.headers['authorization'];
    if (!authHeader) {
        return res.status(401).json({ message: 'Access Denied: No token provided' });
    }

    const parts = authHeader.split(' ');
    const token = parts.length === 2 ? parts[1] : parts[0];
    if (!token) {
        return res.status(401).json({ message: 'Access Denied: No token provided' });
    }

    jwt.verify(token, JWT_SECRET, (err, decoded) => {
        if (err) {
            return res.status(403).json({ message: 'Access Denied: Invalid or expired token' });
        }
        req.user = decoded;
        next();
    });
}

module.exports = authenticateToken;
"""

commit_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits'
actions = [
    {
        'action': 'update',
        'file_path': 'src/index.js',
        'content': fixed_index
    },
    {
        'action': 'update',
        'file_path': 'src/middleware/validate.js',
        'content': fixed_validate
    }
]
payload = json.dumps({'branch': 'main', 'commit_message': 'Restore exact register messages and default export', 'actions': actions}).encode('utf-8')
req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_token, 'Content-Type': 'application/json'}, method='POST')
with urllib.request.urlopen(req_c):
    print("Committed exact match for 901aqv6rw5p7")

patch_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true'
req_p = urllib.request.Request(patch_url, data=b'{}', headers={'Authorization': f'Bearer {NS_TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method='PATCH')
with urllib.request.urlopen(req_p):
    print("Triggered build for 901aqv6rw5p7")

for i in range(12):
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
