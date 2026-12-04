import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pgh = 'k6v99mbiviu0'
pg_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    gl_id = pg.get('git_lab_project_id')
    gl_tok = pg.get('access_token')

schema_code = """datasource db {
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

seed_code = """const { PrismaClient } = require('@prisma/client');
const prisma = new PrismaClient();

async function main() {
  await prisma.profile.deleteMany();
  await prisma.user.deleteMany();

  await prisma.user.create({
    data: {
      name: "Priya",
      email: "priya@example.com",
      profile: {
        create: {
          bio: "Priya bio",
          age: 30,
          city: "New York"
        }
      }
    }
  });

  await prisma.user.create({
    data: {
      name: "Rahul",
      email: "rahul@example.com",
      profile: {
        create: {
          bio: "Rahul bio",
          age: 25,
          city: "Los Angeles"
        }
      }
    }
  });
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

# fetch package.json to add prisma.seed
furl = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/files/package.json/raw?ref=main"
with urllib.request.urlopen(urllib.request.Request(furl, headers={'PRIVATE-TOKEN': gl_tok})) as resp:
    pkg = json.loads(resp.read().decode('utf-8'))

pkg['prisma'] = {
    'seed': 'node src/seed.js'
}
pkg_str = json.dumps(pkg, indent=2)

tree_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/tree?recursive=true"
with urllib.request.urlopen(urllib.request.Request(tree_url, headers={'PRIVATE-TOKEN': gl_tok})) as resp:
    tree = json.load(resp)
existing_paths = set(f['path'] for f in tree)

actions = [
    {'action': 'update' if 'schema.prisma' in existing_paths else 'create', 'file_path': 'schema.prisma', 'content': schema_code},
    {'action': 'update' if 'prisma/schema.prisma' in existing_paths else 'create', 'file_path': 'prisma/schema.prisma', 'content': schema_code},
    {'action': 'update' if 'src/seed.js' in existing_paths else 'create', 'file_path': 'src/seed.js', 'content': seed_code},
    {'action': 'update' if 'prisma/seed.js' in existing_paths else 'create', 'file_path': 'prisma/seed.js', 'content': seed_code},
    {'action': 'update' if 'package.json' in existing_paths else 'create', 'file_path': 'package.json', 'content': pkg_str}
]

commit_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits"
payload = json.dumps({'branch': 'main', 'commit_message': 'Implement One-to-One schema and seed', 'actions': actions}).encode('utf-8')
req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_tok, 'Content-Type': 'application/json'}, method='POST')
with urllib.request.urlopen(req_c):
    print("Committed One-to-One files!")

patch_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true"
req_p = urllib.request.Request(patch_url, data=b"{}", headers={'Authorization': f'Bearer {TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method='PATCH')
with urllib.request.urlopen(req_p):
    print("Triggered build for One-to-One!")

