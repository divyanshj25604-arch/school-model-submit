import os
import urllib.request, json, time

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}
pgh = 'aajyvpbg45uc'

url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
req = urllib.request.Request(url, headers=HEADERS)
with urllib.request.urlopen(req) as resp:
    pg = json.loads(resp.read().decode())
    gl_id = pg.get('git_lab_project_id')
    gl_token = pg.get('access_token')

schema_content = """datasource db {
  url      = env("DATABASE_URL")
  provider = "mysql"
}

generator client {
  provider = "prisma-client-js"
}

model User {
  id      Int      @id @default(autoincrement())
  name    String
  email   String   @unique
  profile Profile?
}

model Profile {
  id     Int    @id @default(autoincrement())
  bio    String
  age    Int
  city   String
  userId Int    @unique
  user   User   @relation(fields: [userId], references: [id])
}
"""

seed_content = """const { prisma } = require('../db/config');

async function main() {
  await prisma.profile.deleteMany();
  await prisma.user.deleteMany();

  await prisma.user.create({
    data: {
      name: 'Priya',
      email: 'priya@example.com',
      profile: {
        create: {
          bio: 'Priya bio',
          age: 30,
          city: 'New York'
        }
      }
    }
  });

  await prisma.user.create({
    data: {
      name: 'Rahul',
      email: 'rahul@example.com',
      profile: {
        create: {
          bio: 'Rahul bio',
          age: 25,
          city: 'Los Angeles'
        }
      }
    }
  });

  console.log('Seeded Priya and Rahul with profiles successfully');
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

# Let's inspect package.json of aajyvpbg45uc
import urllib.parse
f_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/files/package.json/raw?ref=main'
req_f = urllib.request.Request(f_url, headers={'PRIVATE-TOKEN': gl_token})
with urllib.request.urlopen(req_f) as fresp:
    pkg = json.load(fresp)

pkg['prisma'] = { 'seed': 'node src/seed.js' }
pkg_content = json.dumps(pkg, indent=2)

commit_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits'
actions = [
    {
        'action': 'update',
        'file_path': 'schema.prisma',
        'content': schema_content
    },
    {
        'action': 'update',
        'file_path': 'package.json',
        'content': pkg_content
    }
]

# Check if src/seed.js exists
tree_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/tree?recursive=true'
req_t = urllib.request.Request(tree_url, headers={'PRIVATE-TOKEN': gl_token})
with urllib.request.urlopen(req_t) as tresp:
    tree = json.load(tresp)
    paths = [x['path'] for x in tree]

if 'src/seed.js' in paths:
    actions.append({'action': 'update', 'file_path': 'src/seed.js', 'content': seed_content})
else:
    actions.append({'action': 'create', 'file_path': 'src/seed.js', 'content': seed_content})

payload = json.dumps({'branch': 'main', 'commit_message': 'Add schema, seed script, and package.json config', 'actions': actions}).encode('utf-8')
req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_token, 'Content-Type': 'application/json'}, method='POST')
with urllib.request.urlopen(req_c):
    print("Committed files for aajyvpbg45uc")

patch_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true'
req_p = urllib.request.Request(patch_url, data=b'{}', headers={'Authorization': f'Bearer {NS_TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method='PATCH')
with urllib.request.urlopen(req_p):
    print("Triggered build for aajyvpbg45uc")
