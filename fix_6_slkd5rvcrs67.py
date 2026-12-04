import os
import json
import time
import urllib.request
import urllib.error

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {
    'Authorization': f'Bearer {TOKEN}',
    'User-Agent': 'Mozilla/5.0',
    'Content-Type': 'application/json',
}

FIXES = {
    'b93em3nx9cms': (
        'Order Total Filter',
        """const fs = require('fs');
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
    ),
    'm2l4oid7y2bi': (
        'The Broken Counter (Memory Leak)',
        """const fs = require('fs');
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
    ),
    '4mw5p5bvdvg7': (
        'Build Your Own REPL - II',
        """const readline = require("readline");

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
    ),
    'bxn9k64pdvjd': (
        'Student Registration Log File',
        """const fs = require("fs");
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
    ),
    'jo4qqymx4421': (
        'The Chat Hub: Setup & The Listener',
        """const EventEmitter = require('events');

const chatSystem = new EventEmitter();

chatSystem.on('messageReceived', (data) => {
    console.log(`[Notification]: New message from ${data.username}!`);
    console.log(`"${data.text}"`);
});

module.exports = { chatSystem };
"""
    ),
    'inf2yn8omizb': (
        'The Chat Hub: Capturing Terminal Input Once',
        """const readline = require('readline');

const rl = readline.createInterface({
    input: process.stdin,
    output: process.stdout
});

rl.question('Enter sender name: ', (nameInput) => {
    const currentName = nameInput.trim() || 'Anonymous';

    rl.question(`Type message for ${currentName}: `, (messageInput) => {
        console.log(`Captured: ${currentName} wants to say "${messageInput}"`);
        rl.close();
    });
});

module.exports = { rl };
"""
    ),
}

def main():
    for pgh, (title, code) in FIXES.items():
        pg = json.loads(urllib.request.urlopen(urllib.request.Request(f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/', headers=HEADERS)).read())
        gl_id, gl_tok = pg['git_lab_project_id'], pg['access_token']
        commit_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits'
        payload = json.dumps({
            'branch': 'main',
            'commit_message': f'Fix {title}',
            'actions': [{'action': 'update', 'file_path': 'src/index.js', 'content': code}],
        }).encode('utf-8')
        try:
            urllib.request.urlopen(urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_tok, 'Content-Type': 'application/json'}, method='POST'))
        except urllib.error.HTTPError as ce:
            print(f'[WARN] Commit {title}: {ce.code}')
        build_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true'
        urllib.request.urlopen(urllib.request.Request(build_url, data=b'{}', headers=HEADERS, method='PATCH'))
        print(f'FIXED & TRIGGERED: {title} ({pgh})')
        time.sleep(0.9)

if __name__ == '__main__':
    main()
