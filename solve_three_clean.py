import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

# 1. Author and Books (8tqlhxtffpyn)
author_books_code = """const express = require('express');
const { PrismaClient } = require('@prisma/client');
const { PrismaMariaDb } = require('@prisma/adapter-mariadb');
const dotenv = require('dotenv');

dotenv.config();

const app = express();

const adapter = new PrismaMariaDb(process.env.DATABASE_URL.replace(/^mysql:/, 'mariadb:'));
const prisma = new PrismaClient({ adapter });

app.use(express.json());

app.get('/', (req, res) => {
  res.status(200).send("Hello World!!");
});

async function createAuthorWithBooks(name, bookTitles) {
  return await prisma.author.create({
    data: {
      name: name,
      books: {
        create: (bookTitles || []).map(title => ({ title }))
      }
    },
    include: {
      books: true
    }
  });
}

async function getAuthorWithBooks(authorId) {
  return await prisma.author.findUnique({
    where: { id: authorId },
    include: {
      books: true
    }
  });
}

const port = process.env.PORT || 3000;

app.listen(port, () => {
  console.log('Server is running on port ' + port);
});

module.exports = { app, prisma, createAuthorWithBooks, getAuthorWithBooks };
"""

# 2. Query Users with Posts (tlme5pmkie25)
users_posts_code = """const express = require('express');
const { PrismaClient } = require('@prisma/client');
const { PrismaMariaDb } = require('@prisma/adapter-mariadb');
const dotenv = require('dotenv');

dotenv.config();

const app = express();

const adapter = new PrismaMariaDb(process.env.DATABASE_URL.replace(/^mysql:/, 'mariadb:'));
const prisma = new PrismaClient({ adapter });

app.use(express.json());

app.get('/', (req, res) => {
  res.status(200).send("Hello World!!");
});

async function getUserWithPublishedPosts(userId) {
  return await prisma.user.findUnique({
    where: { id: userId },
    include: {
      posts: {
        where: { published: true }
      }
    }
  });
}

async function getAllUsersWithPostCounts() {
  return await prisma.user.findMany({
    include: {
      _count: {
        select: { posts: true }
      }
    }
  });
}

const port = process.env.PORT || 3000;

app.listen(port, () => {
  console.log('Server is running on port ' + port);
});

module.exports = { app, prisma, getUserWithPublishedPosts, getAllUsersWithPostCounts };
"""

# 3. Student Check-In System (6w8z3rjao7vw)
checkin_code = """const express = require("express");
const EventEmitter = require("events");
const fs = require("fs");
const path = require("path");

const app = express();
const attendanceSystem = new EventEmitter();

app.use(express.json());

const csvFilePath = path.join(__dirname, "attendance_9am_class.csv");
if (!fs.existsSync(csvFilePath)) {
    fs.writeFileSync(csvFilePath, "Student Name,Time,Status\\n");
}

app.post("/checkin", (req, res) => {
    const { name } = req.body;
    if (typeof name !== 'string' || name.trim().length === 0) {
        return res.status(400).json({ error: "Invalid student name" });
    }

    const trimmedName = name.trim();
    const capturedDate = new Date();
    const timeISO = capturedDate.toISOString();

    const cutoff = new Date(capturedDate);
    cutoff.setHours(9, 0, 0, 0);

    const status = capturedDate <= cutoff ? "On Time" : "Late";

    setImmediate(() => {
        attendanceSystem.emit("studentArrived", {
            name: trimmedName,
            time: timeISO,
            status: status
        });
    });

    return res.status(200).json({
        message: "Check-in recorded",
        student: {
            name: trimmedName,
            time: timeISO,
            status: status
        }
    });
});

if (require.main === module) {
    app.listen(3000);
}

module.exports = { app, attendanceSystem };
"""

tasks = [
    ("One-to-Many: Author and Books", "8tqlhxtffpyn", author_books_code),
    ("Query Users with Their Posts", "tlme5pmkie25", users_posts_code),
    ("Part 1: Student Check-In System", "6w8z3rjao7vw", checkin_code)
]

for name, pgh, code in tasks:
    print(f"\nProcessing {name} ({pgh})...")
    pg_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/"
    with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
        pg = json.load(resp)
        gl_id = pg.get('git_lab_project_id')
        gl_tok = pg.get('access_token')

    commit_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits"
    payload = json.dumps({'branch': 'main', 'commit_message': f'Solve {name}', 'actions': [{'action': 'update', 'file_path': 'src/index.js', 'content': code}]}).encode('utf-8')
    req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_tok, 'Content-Type': 'application/json'}, method='POST')
    try:
        with urllib.request.urlopen(req_c):
            print(f"Committed {name}!")
    except Exception as e:
        print(f"Commit error {name}: {e}")

    patch_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true"
    req_p = urllib.request.Request(patch_url, data=b"{}", headers={'Authorization': f'Bearer {TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method='PATCH')
    try:
        with urllib.request.urlopen(req_p):
            print(f"Triggered build for {name}!")
    except Exception as e:
        print(f"Build trigger error {name}: {e}")
    time.sleep(1)

