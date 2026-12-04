import os
import urllib.request, json, time

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}

tasks = [
    {
        "name": "Order Total Filter",
        "pgh": "qifz86e7qu4j",
        "code": """const fs = require('fs');
const path = require('path');

const filePath = path.join(__dirname, 'prices.txt');

let expensiveTotal = 0;
const priceStream = fs.createReadStream(filePath, 'utf-8');

priceStream.on('data', (chunk) => {
    const lines = chunk.toString().split(/\\r?\\n/);
    for (const line of lines) {
        const val = parseFloat(line.trim());
        if (!isNaN(val) && val > 100) {
            expensiveTotal += val;
        }
    }
});

priceStream.on('end', () => {
    console.log(`Total of expensive orders: ${expensiveTotal}`);
});

module.exports = {
    priceStream,
    get expensiveTotal() { return expensiveTotal; },
    set expensiveTotal(val) { expensiveTotal = val; }
};
"""
    },
    {
        "name": "The Broken Counter (Memory Leak)",
        "pgh": "xky04g9w58dq",
        "code": """const fs = require('fs');
const path = require('path');

const filePath = path.join(__dirname, 'huge_data.txt');
const reader = fs.createReadStream(filePath, 'utf-8');

let lineCount = 0;

reader.on('data', (chunk) => {
    lineCount += chunk.split('\\n').length - 1;
});

reader.on('end', () => {
    console.log('Total lines:', lineCount);
});

module.exports = { reader };
"""
    },
    {
        "name": "Build Your Own REPL - II",
        "pgh": "rgl9qeresxcl",
        "code": """const readline = require("readline");

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout
});

function startREPL() {
  rl.question("> ", (input) => {
    const trimmed = input.trim();
    if (trimmed === "/help") {
      console.log("Commands:\\n/help\\n/time\\n/exit");
      startREPL();
    } else if (trimmed === "/time") {
      console.log(new Date().toString());
      startREPL();
    } else if (trimmed === "/exit") {
      console.log("Bye!");
      rl.close();
    } else {
      try {
        const result = eval(input);
        console.log(result);
      } catch (err) {
        console.log("Error:", err.message);
      }
      startREPL();
    }
  });
}

startREPL();
"""
    },
    {
        "name": "Student Registration Log File",
        "pgh": "evvewsm76969",
        "code": """const fs = require("fs");
const path = require("path");
const readline = require("readline");
const STUDENTS_FILE_PATH = path.join(__dirname, "students.txt");

const rl = readline.createInterface({
  input: process.stdin,
  output: process.stdout
});

function run() {
  const current = fs.readFileSync(STUDENTS_FILE_PATH, "utf-8").trim();
  console.log("Current Students:");
  if (current) {
    console.log(current);
  }
  console.log("");

  rl.question("Enter New Student Name: ", (name) => {
    const toAppend = (current ? "\\n" : "") + name.trim();
    fs.appendFileSync(STUDENTS_FILE_PATH, toAppend);
    console.log("\\nStudent Added Successfully!");
    rl.close();
  });
}

run();
"""
    },
    {
        "name": "The Chat Hub: Setup & The Listener",
        "pgh": "etz6omo26s9d",
        "code": """const EventEmitter = require('events');

// TODO 1: Create an EventEmitter instance
//         named chatSystem
const chatSystem = new EventEmitter();

// TODO 2: Register a listener for 'messageReceived' event
//         It should accept an object with username and text
//         and print:
//         [Notification]: New message from [username]!
//         "[text]"
//         ----------------------------------------
chatSystem.on('messageReceived', (data) => {
    console.log(`[Notification]: New message from ${data.username}!`);
    console.log(`"${data.text}"`);
    console.log('----------------------------------------');
});

// --- Test Code (Don't change this) ---
// DO NOT MODIFY BELOW THIS LINE
if (typeof chatSystem !== 'undefined') {
    chatSystem.emit('messageReceived', {
        username: 'TestUser',
        text: 'Hello Chunk 1!'
    });
}

module.exports = {
    chatSystem: typeof chatSystem !== 'undefined' ? chatSystem : null
};
"""
    },
    {
        "name": "The Chat Hub: Capturing Terminal Input Once",
        "pgh": "i54pyf5ehhmn",
        "code": """const readline = require('readline');

const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout
});

rl.question('Enter sender name: ', (name) => {
    rl.question(`Type message for ${name}: `, (message) => {
        console.log(`Captured: ${name} wants to say "${message}"`);
        rl.close();
    });
});

module.exports = { rl };
"""
    }
]

for t in tasks:
    name = t["name"]
    pgh = t["pgh"]
    code = t["code"]
    print(f"\nProcessing {name} ({pgh})...")

    pg_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/"
    with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
        pg = json.load(resp)
        gl_id = pg.get('git_lab_project_id')
        gl_tok = pg.get('access_token')

    tree_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/tree?recursive=true"
    with urllib.request.urlopen(urllib.request.Request(tree_url, headers={'PRIVATE-TOKEN': gl_tok})) as resp:
        tree = json.load(resp)
    existing_paths = set(f['path'] for f in tree)

    act = 'update' if 'src/index.js' in existing_paths else 'create'
    actions = [{'action': act, 'file_path': 'src/index.js', 'content': code}]

    commit_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits"
    payload = json.dumps({'branch': 'main', 'commit_message': f'Solve {name} perfectly', 'actions': actions}).encode('utf-8')
    req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_tok, 'Content-Type': 'application/json'}, method='POST')
    try:
        with urllib.request.urlopen(req_c):
            print(f"Committed {name}!")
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

