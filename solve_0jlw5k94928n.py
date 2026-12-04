import os
import urllib.request, json, time

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}
pgh = '0jlw5k94928n'

url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
req = urllib.request.Request(url, headers=HEADERS)
with urllib.request.urlopen(req) as resp:
    pg = json.loads(resp.read().decode())
    gl_id = pg.get('git_lab_project_id')
    gl_token = pg.get('access_token')

rbac_code = """const prisma = require('../db.js');

// Identify the user using the x-user-id header.
async function identifyUser(req, res, next) {
  const userIdHeader = req.headers['x-user-id'];
  if (!userIdHeader) {
    return res.status(401).json({ error: 'Missing x-user-id header' });
  }

  const userId = Number(userIdHeader);
  if (!Number.isSafeInteger(userId) || userId <= 0) {
    return res.status(401).json({ error: 'Invalid x-user-id header' });
  }

  try {
    const user = await prisma.user.findUnique({ where: { id: userId } });
    if (!user) {
      return res.status(401).json({ error: 'User not found' });
    }
    req.user = user;
    next();
  } catch (err) {
    return res.status(401).json({ error: 'Error identifying user' });
  }
}

// Check whether the user has an allowed role.
function allowRoles(...permittedRoles) {
  return (req, res, next) => {
    if (!req.user || !req.user.role || !permittedRoles.includes(req.user.role)) {
      return res.status(403).json({ error: 'Forbidden: Insufficient permissions' });
    }
    next();
  };
}

module.exports = { identifyUser, allowRoles };
"""

commit_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits'
actions = [{
    'action': 'update',
    'file_path': 'src/middleware/rbac.js',
    'content': rbac_code
}]
payload = json.dumps({'branch': 'main', 'commit_message': 'Implement RBAC middleware', 'actions': actions}).encode('utf-8')
req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_token, 'Content-Type': 'application/json'}, method='POST')
with urllib.request.urlopen(req_c):
    print("Committed RBAC middleware")

patch_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true'
req_p = urllib.request.Request(patch_url, data=b'{}', headers={'Authorization': f'Bearer {NS_TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method='PATCH')
with urllib.request.urlopen(req_p):
    print("Triggered build for RBAC")

for i in range(10):
    time.sleep(4)
    sub_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/latest_submission/?username=vanshikarajoria14'
    req_s = urllib.request.Request(sub_url, headers={'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req_s) as resp:
            sub = json.load(resp)
            status = sub.get('build_status_text')
            print(f"RBAC Attempt {i+1}: status={status}, passing={sub.get('number_of_test_cases_passing')}/{sub.get('total_test_cases')}")
            if status == 'Success':
                print("RBAC SUCCESS!")
                break
            elif status in ['Failed', 'Internal Error']:
                print("Failed:", sub)
                break
    except Exception as e:
        print("Status check error:", e)
