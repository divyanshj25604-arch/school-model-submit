import os
import urllib.request, json, time

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}
pgh = '85s051btl8li'

url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
req = urllib.request.Request(url, headers=HEADERS)
with urllib.request.urlopen(req) as resp:
    pg = json.loads(resp.read().decode())
    gl_id = pg.get('git_lab_project_id')
    gl_token = pg.get('access_token')

seed_content = """const { PrismaClient } = require('@prisma/client');
const prisma = new PrismaClient();

const usersData = [
  { name: 'Alice Johnson', email: 'alice@example.com', age: 30 },
  { name: 'Bob Smith', email: 'bob@example.com', age: 25 },
  { name: 'Charlie Brown', email: 'charlie@example.com', age: 35 }
];

async function main() {
  await prisma.user.createMany({
    data: usersData,
    skipDuplicates: true
  });
  console.log('Seeded users successfully');
}

main()
  .catch((e) => {
    console.error(e);
    process.exit(1);
  })
  .finally(async () => {
    await prisma.$disconnect();
  });
"""

# Check if src/seed.js exists in tree or not
commit_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits'
actions = [
    {
        'action': 'create',
        'file_path': 'src/seed.js',
        'content': seed_content
    }
]
payload = json.dumps({'branch': 'main', 'commit_message': 'Add src/seed.js', 'actions': actions}).encode('utf-8')
req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_token, 'Content-Type': 'application/json'}, method='POST')
try:
    with urllib.request.urlopen(req_c):
        print("Created src/seed.js")
except Exception as e:
    print("Create failed, trying update:", e)
    actions[0]['action'] = 'update'
    payload = json.dumps({'branch': 'main', 'commit_message': 'Update src/seed.js', 'actions': actions}).encode('utf-8')
    req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_token, 'Content-Type': 'application/json'}, method='POST')
    with urllib.request.urlopen(req_c):
        print("Updated src/seed.js")

patch_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true'
req_p = urllib.request.Request(patch_url, data=b'{}', headers={'Authorization': f'Bearer {NS_TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method='PATCH')
with urllib.request.urlopen(req_p):
    print("Triggered build for 85s051btl8li")

