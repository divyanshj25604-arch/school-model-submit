import os
import urllib.request, json, urllib.parse

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pghs = [
    ('85s051btl8li', 'Prisma Seeding'),
    ('aajyvpbg45uc', 'Seeding - One-To-One Relationship')
]

for pgh, title in pghs:
    print(f"\n==================== {title} ({pgh}) ====================")
    url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req) as resp:
        pg = json.loads(resp.read().decode())
        gl_id = pg.get('git_lab_project_id')
        gl_token = pg.get('access_token')
        aq = pg.get('assignment_question', {})
        print("Question Text:\n", aq.get('question_text'))

    tree_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/tree?recursive=true'
    req_t = urllib.request.Request(tree_url, headers={'PRIVATE-TOKEN': gl_token})
    with urllib.request.urlopen(req_t) as tresp:
        tree = json.load(tresp)
        paths = [x['path'] for x in tree]
        print("Files in repo:", paths)

    for f in ['schema.prisma', 'src/seed.js', 'src/index.js', 'db/config.js', 'package.json']:
        if f in paths:
            encoded_path = urllib.parse.quote(f, safe='')
            f_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/files/{encoded_path}/raw?ref=main'
            req_f = urllib.request.Request(f_url, headers={'PRIVATE-TOKEN': gl_token})
            try:
                with urllib.request.urlopen(req_f) as fresp:
                    print(f"--- {f} ---")
                    print(fresp.read().decode('utf-8'))
            except Exception as e:
                print(f"Error reading {f}: {e}")
