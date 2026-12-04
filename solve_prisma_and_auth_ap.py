import os
import urllib.request, json, time

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}
CID = 'clbqs5nn2v57'

tasks = [
    {
        "name": "Implement Role-Based Access Control",
        "asg": "81hn11d0xskq",
        "qh": "794l71zec3im",
        "files": {
            "src/middleware/rbac.js": """const prisma = require('../db.js');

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
        }
    },
    {
        "name": "Build a WebSeries Table Using Prisma",
        "asg": "34af6o5um6he",
        "qh": "lh7andybfm6f",
        "files": {
            "schema.prisma": """datasource db {
  provider = "mysql"
  url      = env("DATABASE_URL")
}

generator client {
  provider = "prisma-client-js"
}

model WebSeries {
  id          Int     @id @default(autoincrement())
  title       String
  genre       String
  releaseYear Int
  isActive    Boolean @default(true)
}
""",
            "prisma/schema.prisma": """datasource db {
  provider = "mysql"
  url      = env("DATABASE_URL")
}

generator client {
  provider = "prisma-client-js"
}

model WebSeries {
  id          Int     @id @default(autoincrement())
  title       String
  genre       String
  releaseYear Int
  isActive    Boolean @default(true)
}
"""
        }
    },
    {
        "name": "Create a Prisma User Model for WebSeries",
        "asg": "34af6o5um6he",
        "qh": "jh94to8mpxj9",
        "files": {
            "schema.prisma": """datasource db {
  url      = env("DATABASE_URL")
  provider = "mysql"
}

generator client {
  provider = "prisma-client-js"
}

model User {
  id          Int      @id @default(autoincrement())
  name        String
  email       String   @unique
  password    String
  role        String   @default("guest")
  preferences Json?
  createdAt   DateTime @default(now())
  updatedAt   DateTime @updatedAt
}
""",
            "prisma/schema.prisma": """datasource db {
  url      = env("DATABASE_URL")
  provider = "mysql"
}

generator client {
  provider = "prisma-client-js"
}

model User {
  id          Int      @id @default(autoincrement())
  name        String
  email       String   @unique
  password    String
  role        String   @default("guest")
  preferences Json?
  createdAt   DateTime @default(now())
  updatedAt   DateTime @updatedAt
}
"""
        }
    },
    {
        "name": "Create Product Inventory Model using Prisma",
        "asg": "w6p56khqbajt",
        "qh": "snebnci1xrig",
        "files": {
            "schema.prisma": """datasource db {
  url      = env("DATABASE_URL")
  provider = "mysql"
}

generator client {
  provider = "prisma-client-js"
}

model ProductInventory {
  id          Int      @id @default(autoincrement())
  productName String
  sku         String   @unique
  price       Float
  quantity    Int
  description String?
  createdAt   DateTime @default(now())
  updatedAt   DateTime @updatedAt
}
""",
            "prisma/schema.prisma": """datasource db {
  url      = env("DATABASE_URL")
  provider = "mysql"
}

generator client {
  provider = "prisma-client-js"
}

model ProductInventory {
  id          Int      @id @default(autoincrement())
  productName String
  sku         String   @unique
  price       Float
  quantity    Int
  description String?
  createdAt   DateTime @default(now())
  updatedAt   DateTime @updatedAt
}
"""
        }
    },
    {
        "name": "Prisma Seeding",
        "asg": "1yb8689dvb5t",
        "qh": "yfb5dr63o4o2",
        "files": {
            "schema.prisma": """datasource db {
  url      = env("DATABASE_URL")
  provider = "mysql"
}

generator client {
  provider = "prisma-client-js"
}

model User {
  id    Int     @id @default(autoincrement())
  email String  @unique
  name  String
  age   Int
}
""",
            "prisma/schema.prisma": """datasource db {
  url      = env("DATABASE_URL")
  provider = "mysql"
}

generator client {
  provider = "prisma-client-js"
}

model User {
  id    Int     @id @default(autoincrement())
  email String  @unique
  name  String
  age   Int
}
""",
            "src/seed.js": """const { PrismaClient } = require('@prisma/client');
const prisma = new PrismaClient();

async function main() {
  await prisma.user.createMany({
    data: [
      { name: 'Alice Johnson', email: 'alice@example.com', age: 30 },
      { name: 'Bob Smith', email: 'bob@example.com', age: 25 },
      { name: 'Charlie Brown', email: 'charlie@example.com', age: 35 }
    ]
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
""",
            "prisma/seed.js": """const { PrismaClient } = require('@prisma/client');
const prisma = new PrismaClient();

async function main() {
  await prisma.user.createMany({
    data: [
      { name: 'Alice Johnson', email: 'alice@example.com', age: 30 },
      { name: 'Bob Smith', email: 'bob@example.com', age: 25 },
      { name: 'Charlie Brown', email: 'charlie@example.com', age: 35 }
    ]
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
        }
    }
]

for t in tasks:
    name = t["name"]
    asg = t["asg"]
    qh = t["qh"]
    files = t["files"]
    print(f"\nProcessing {name} ({qh})...")

    det_url = f"https://my.newtonschool.co/api/v1/course/h/{CID}/assignment/h/{asg}/question/h/{qh}/details/"
    with urllib.request.urlopen(urllib.request.Request(det_url, headers=HEADERS)) as resp:
        det = json.load(resp)
        pgh = det.get('hash')
    print(f"PGH: {pgh}")

    pg_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/"
    with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
        pg = json.load(resp)
        gl_id = pg.get('git_lab_project_id')
        gl_tok = pg.get('access_token')

    tree_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/tree?recursive=true"
    with urllib.request.urlopen(urllib.request.Request(tree_url, headers={'PRIVATE-TOKEN': gl_tok})) as resp:
        tree = json.load(resp)
    existing_paths = set(f['path'] for f in tree)

    actions = []
    for path_str, content in files.items():
        act = 'update' if path_str in existing_paths else 'create'
        actions.append({'action': act, 'file_path': path_str, 'content': content})

    commit_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits"
    payload = json.dumps({'branch': 'main', 'commit_message': f'Solve {name}', 'actions': actions}).encode('utf-8')
    req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_tok, 'Content-Type': 'application/json'}, method='POST')
    try:
        with urllib.request.urlopen(req_c):
            print(f"Committed {len(actions)} files for {name}!")
    except Exception as e:
        print(f"Commit error {name}: {e}")

    patch_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true"
    req_p = urllib.request.Request(patch_url, data=b'{}', headers={'Authorization': f'Bearer {NS_TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method='PATCH')
    try:
        with urllib.request.urlopen(req_p):
            print(f"Triggered build for {name}!")
    except Exception as e:
        print(f"Build trigger error {name}: {e}")
    time.sleep(1)

