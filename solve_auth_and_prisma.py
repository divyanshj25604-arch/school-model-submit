import os
import urllib.request, json, time

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}

tasks = [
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
            "prisma/migrations/20261122150000_init/migration.sql": """-- CreateTable
CREATE TABLE IF NOT EXISTS `WebSeries` (
    `id` INTEGER NOT NULL AUTO_INCREMENT,
    `title` VARCHAR(191) NOT NULL,
    `genre` VARCHAR(191) NOT NULL,
    `releaseYear` INTEGER NOT NULL,
    `isActive` BOOLEAN NOT NULL DEFAULT true,

    PRIMARY KEY (`id`)
) DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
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
            "src/index.js": """const express = require('express');
const { PrismaClient } = require('@prisma/client');
const dotenv = require('dotenv');

dotenv.config();

const app = express();
const prisma = new PrismaClient();

app.use(express.json());

app.get('/', (req, res) => {
    res.status(200).send("Hello World!!");
});

const port = process.env.PORT || 3000;

app.listen(port, () => {
    console.log("Server is running on port " + port);
});

app.app = app;
app.prisma = prisma;
module.exports = { app, prisma };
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
            "src/index.js": """const express = require('express');
const { PrismaClient } = require('@prisma/client');
const dotenv = require('dotenv');

dotenv.config();

const app = express();
const prisma = new PrismaClient();

app.use(express.json());

app.get('/', (req, res) => {
    res.status(200).send("Hello World!!");
});

const port = process.env.PORT || 3000;

app.listen(port, () => {
    console.log("Server is running on port " + port);
});

app.app = app;
app.prisma = prisma;
module.exports = { app, prisma };
"""
        }
    },
    {
        "name": "Login and Get a Token (81hn)",
        "asg": "81hn11d0xskq",
        "qh": "gfmwudfgzsko",
        "files": {
            "src/index.js": """const express = require("express");
const jwt = require("jsonwebtoken");
const app = express();
app.use(express.json());

const SECRET = "my_super_secret_key";

const user = {
  id: 1,
  username: "john",
  password: "1234",
  name: "John Doe",
  email: "john@example.com",
};

app.post("/login", (req, res) => {
  const { username, password } = req.body || {};

  if (username === user.username && password === user.password) {
    const token = jwt.sign({ userId: user.id }, SECRET, { expiresIn: "15m" });
    return res.status(200).json({ token });
  }

  return res.status(401).json({ message: "Invalid credentials" });
});

function authenticate(req, res, next) {
  const authHeader = req.headers["authorization"];

  if (!authHeader) {
    return res.status(401).json({ message: "Token missing" });
  }

  const parts = authHeader.split(" ");
  if (parts.length !== 2 || parts[0] !== "Bearer" || !parts[1]) {
    return res.status(401).json({ message: "Invalid or expired token" });
  }

  const token = parts[1];

  try {
    const decoded = jwt.verify(token, SECRET);
    req.userId = decoded.userId;
    next();
  } catch (err) {
    return res.status(401).json({ message: "Invalid or expired token" });
  }
}

app.get("/profile", authenticate, (req, res) => {
  if (req.userId !== user.id) {
    return res.status(404).json({ message: "User not found" });
  }
  const { password, ...safeUser } = user;
  res.status(200).json(safeUser);
});

module.exports = app;
"""
        }
    },
    {
        "name": "Login and Get a Token (xyys)",
        "asg": "xyyspdv8nf81",
        "qh": "gfmwudfgzsko",
        "files": {
            "src/index.js": """const express = require("express");
const jwt = require("jsonwebtoken");
const app = express();
app.use(express.json());

const SECRET = "my_super_secret_key";

const user = {
  id: 1,
  username: "john",
  password: "1234",
  name: "John Doe",
  email: "john@example.com",
};

app.post("/login", (req, res) => {
  const { username, password } = req.body || {};

  if (username === user.username && password === user.password) {
    const token = jwt.sign({ userId: user.id }, SECRET, { expiresIn: "15m" });
    return res.status(200).json({ token });
  }

  return res.status(401).json({ message: "Invalid credentials" });
});

function authenticate(req, res, next) {
  const authHeader = req.headers["authorization"];

  if (!authHeader) {
    return res.status(401).json({ message: "Token missing" });
  }

  const parts = authHeader.split(" ");
  if (parts.length !== 2 || parts[0] !== "Bearer" || !parts[1]) {
    return res.status(401).json({ message: "Invalid or expired token" });
  }

  const token = parts[1];

  try {
    const decoded = jwt.verify(token, SECRET);
    req.userId = decoded.userId;
    next();
  } catch (err) {
    return res.status(401).json({ message: "Invalid or expired token" });
  }
}

app.get("/profile", authenticate, (req, res) => {
  if (req.userId !== user.id) {
    return res.status(404).json({ message: "User not found" });
  }
  const { password, ...safeUser } = user;
  res.status(200).json(safeUser);
});

module.exports = app;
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
    
    det_url = f"https://my.newtonschool.co/api/v1/course/h/clbqs5nn2v57/assignment/h/{asg}/question/h/{qh}/details/"
    with urllib.request.urlopen(urllib.request.Request(det_url, headers=HEADERS)) as resp:
        det = json.load(resp)
        pgh = det.get('hash')
        
    pg_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/"
    with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
        pg = json.load(resp)
        gl_id = pg.get('git_lab_project_id')
        gl_tok = pg.get('access_token')
        
    # get existing files in gitlab
    tree_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/tree?recursive=true"
    with urllib.request.urlopen(urllib.request.Request(tree_url, headers={'PRIVATE-TOKEN': gl_tok})) as resp:
        tree = json.load(resp)
    existing_paths = set(f['path'] for f in tree)
    
    actions = []
    for path, content in files.items():
        action = 'update' if path in existing_paths else 'create'
        actions.append({'action': action, 'file_path': path, 'content': content})
        
    commit_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits"
    payload = json.dumps({'branch': 'main', 'commit_message': f'Solve {name}', 'actions': actions}).encode('utf-8')
    req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_tok, 'Content-Type': 'application/json'}, method='POST')
    try:
        with urllib.request.urlopen(req_c):
            pass
        print(f"Committed {len(actions)} files to {gl_id}!")
        patch_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true"
        req_p = urllib.request.Request(patch_url, data=b'{}', headers={'Authorization': f'Bearer {NS_TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method='PATCH')
        with urllib.request.urlopen(req_p):
            pass
        print(f"Triggered build on {pgh}!")
    except Exception as e:
        print(f"Error {name}: {e}")
    time.sleep(2)
