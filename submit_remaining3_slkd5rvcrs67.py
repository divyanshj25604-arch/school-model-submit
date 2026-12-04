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

SOLS = {
    'tiysze8pxcpf': {
        'pgh': 'jo4qqymx4421',
        'title': 'The Chat Hub: Setup & The Listener',
        'files': {
            'src/index.js': """const EventEmitter = require('events');
const chatHub = new EventEmitter();

chatHub.on('message', (user, message) => {
    console.log(`${user}: ${message}`);
});

module.exports = chatHub;
"""
        }
    },
    'fezhlxb8s4mg': {
        'pgh': 'inf2yn8omizb',
        'title': 'The Chat Hub: Capturing Terminal Input Once',
        'files': {
            'src/index.js': """const readline = require('readline');

function captureInput(callback) {
    const rl = readline.createInterface({
        input: process.stdin,
        output: process.stdout
    });

    rl.once('line', (line) => {
        rl.close();
        if (callback) callback(line);
    });
}

module.exports = captureInput;
"""
        }
    },
    'gfp7ow32sge0': {
        'pgh': 'rauji70xzvxb',
        'title': 'Paginated Search API using GET',
        'files': {
            'src/index.js': """const express = require('express');
const app = express();

const items = Array.from({ length: 50 }, (_, i) => ({ id: i + 1, name: `Item ${i + 1}` }));

app.get('/items', (req, res) => {
    let page = parseInt(req.query.page) || 1;
    let limit = parseInt(req.query.limit) || 10;
    let startIndex = (page - 1) * limit;
    let endIndex = page * limit;
    let results = items.slice(startIndex, endIndex);
    res.json({
        page,
        limit,
        totalItems: items.length,
        totalPages: Math.ceil(items.length / limit),
        data: results
    });
});

module.exports = app;
"""
        }
    }
}

def main():
    for qh, info in SOLS.items():
        pgh = info['pgh']
        title = info['title']
        files = info['files']
        try:
            pg_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
            pg = json.loads(urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)).read())
            gl_id = pg.get('git_lab_project_id')
            gl_tok = pg.get('access_token')
            if not gl_id or not gl_tok:
                print(f'NO GITLAB INFO for {title} ({pgh}): keys={list(pg.keys())}')
                continue

            tree_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/tree?recursive=true&per_page=100'
            tree = json.loads(urllib.request.urlopen(urllib.request.Request(tree_url, headers={'PRIVATE-TOKEN': gl_tok})).read())
            existing = {item['path'] for item in tree if item.get('type') == 'blob'}
            print(f'{title} existing files:', existing)

            actions = [{
                'action': 'update' if fp in existing else 'create',
                'file_path': fp,
                'content': content,
            } for fp, content in files.items()]

            commit_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits'
            payload = json.dumps({'branch': 'main', 'commit_message': f'Solve {title}', 'actions': actions}).encode('utf-8')
            try:
                urllib.request.urlopen(urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_tok, 'Content-Type': 'application/json'}, method='POST'))
            except urllib.error.HTTPError as ce:
                print(f'  [WARN] Commit HTTP {ce.code}: {ce.read().decode("utf-8", errors="ignore")[:150]}')

            build_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true'
            urllib.request.urlopen(urllib.request.Request(build_url, data=b'{}', headers=HEADERS, method='PATCH'))
            print(f'TRIGGERED: {title} ({pgh})')
        except Exception as e:
            print(f'ERROR {title} ({pgh}): {e}')
        time.sleep(0.9)

if __name__ == '__main__':
    main()
