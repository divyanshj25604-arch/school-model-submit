import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pgh = '39bm9vs4qlhr'
pg_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    gl_id = pg.get('git_lab_project_id')
    gl_tok = pg.get('access_token')

code = """const prisma = require('../db.js');

async function identifyUser(req, res, next) {
  const userIdHeader = req.headers['x-user-id'];
  if (!userIdHeader) {
    return res.status(401).json({ error: "Missing x-user-id header" });
  }

  const userId = Number(userIdHeader);
  if (isNaN(userId)) {
    return res.status(401).json({ error: "Invalid user ID" });
  }

  try {
    const user = await prisma.user.findUnique({
      where: { id: userId }
    });

    if (!user) {
      return res.status(401).json({ error: "User not found" });
    }

    req.user = user;
    next();
  } catch (err) {
    return res.status(401).json({ error: "Authentication failed" });
  }
}

function allowRoles(...permittedRoles) {
  return (req, res, next) => {
    if (!req.user || !req.user.role) {
      return res.status(403).json({ error: "Access denied" });
    }

    if (!permittedRoles.includes(req.user.role)) {
      return res.status(403).json({ error: "Forbidden: insufficient permissions" });
    }

    next();
  };
}

module.exports = { identifyUser, allowRoles };
"""

commit_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits"
payload = json.dumps({'branch': 'main', 'commit_message': 'Exact RBAC from accepted', 'actions': [{'action': 'update', 'file_path': 'src/middleware/rbac.js', 'content': code}]}).encode('utf-8')
req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_tok, 'Content-Type': 'application/json'}, method='POST')
with urllib.request.urlopen(req_c):
    print("Committed rbac.js!")

patch_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true"
req_p = urllib.request.Request(patch_url, data=b'{}', headers={'Authorization': f'Bearer {TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method='PATCH')
with urllib.request.urlopen(req_p):
    print("Triggered build!")

