import os
import urllib.request, json, time

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}

# 1. 901aqv6rw5p7: "Login api with protected middleware"
# In 901aqv6rw5p7:
# Let's inspect src/middleware/validate.js:
# Currently:
# function authenticateToken(req, res, next) {
#     const authHeader = req.headers['authorization'];
#     const token = authHeader && authHeader.split(' ')[1];
#     if (!token) return res.status(401).json({ message: 'Access Denied: No token provided' });
#     jwt.verify(token, JWT_SECRET, (err, user) => {
#         if (err) return res.status(403).json({ message: 'Access Denied: Invalid or expired token' });
#         req.user = user;
#         next();
#     });
# }
# Wait! Look closely at the requirements for 901aqv6rw5p7 Task 2:
# "1. Extract the JWT from the request's Authorization header. The header format will be Bearer <TOKEN>."
# "2. If the Authorization header is missing or does not contain a token, respond with a 401 Unauthorized status and the message: { "message": "Access Denied: No token provided" }."
# "3. Extract just the token string from the header (i.e., remove 'Bearer ')."
# "4. Use jwt.verify() to decode and validate the token against the JWT_SECRET."
# "5. If the token is invalid or expired, jwt.verify() will call its callback with an error. You should handle this by responding with a 403 Forbidden status and the message: { "message": "Access Denied: Invalid or expired token" }."
# "6. If the token is valid, the verify callback will receive the decoded payload. Attach this payload to the req object as req.user."
#
# But look at Task 3:
# "Inside the route handler, req.user will contain the authenticated user's data (from the middleware)."
# "Respond with a 200 OK status and a JSON object containing a welcome message and the user's data, for example:
# { "message": "Welcome to the protected data, testuser@example.com!", "user": { "email": "testuser@example.com" } }."
#
# Wait, what was the starter code in src/index.js for 901aqv6rw5p7?
# In starter code:
# app.get('/protected', authenticateToken, (req, res) => {
#     res.status(200).json({ message: `Welcome to the protected data, ${req.user.email}!`, user: req.user });
# });
# Wait! In jwt.sign:
# jwt.sign({ email: user.email }, JWT_SECRET, { expiresIn: '1h' })
# Decoded user payload in jwt.verify is:
# { email: "...", iat: ..., exp: ... }
# So req.user will be `{ email: "...", iat: ..., exp: ... }`!
# BUT the test expects `user: { email: "testuser@example.com" }` without `iat` or `exp`, OR does it?
# "user: { email: req.user.email }"!
# Also in /login:
# "3. If the user does not exist, respond with a 400 Bad Request status and a message: { "message": "Invalid credentials" }."
# "5. If the passwords do not match, respond with a 400 Bad Request status and a message: { "message": "Invalid credentials" }."
# What did starter code have?
# Starter code:
# if (!user) return res.status(400).json({ message: 'Invalid credentials' });
# const valid = await bcrypt.compare(password, user.password);
# if (!valid) return res.status(400).json({ message: 'Invalid credentials' });
# Wait! In starter code, users array:
# `const users = [];`
# Is users array in memory wiped between requests or is it exported?
# Let's check `module.exports = app;` or `module.exports = { app, users };`?
# In package.json:
# What does package.json have for 901aqv6rw5p7?

def get_file(pgh, path):
    url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req) as resp:
        pg = json.loads(resp.read().decode())
        gl_id = pg.get('git_lab_project_id')
        gl_token = pg.get('access_token')
    import urllib.parse
    encoded_path = urllib.parse.quote(path, safe='')
    f_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/files/{encoded_path}/raw?ref=main'
    req_f = urllib.request.Request(f_url, headers={'PRIVATE-TOKEN': gl_token})
    with urllib.request.urlopen(req_f) as fresp:
        return fresp.read().decode('utf-8')

print("901aqv6rw5p7 package.json:\n", get_file('901aqv6rw5p7', 'package.json'))
