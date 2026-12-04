import os
import urllib.request, json, urllib.parse

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pghs = [
    ('aajyvpbg45uc', 'Seeding - One-To-One Relationship'),
    ('85s051btl8li', 'Prisma Seeding'),
    ('901aqv6rw5p7', 'Login api with protected middleware'),
    ('0jlw5k94928n', 'Implement Role-Based Access Control'),
    ('wachdekia4k0', 'Login and Get a Token')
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
        print("Question Text:\n", aq.get('question_text')[:400] if aq.get('question_text') else "No question text")

    tree_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/tree?recursive=true'
    req_t = urllib.request.Request(tree_url, headers={'PRIVATE-TOKEN': gl_token})
    with urllib.request.urlopen(req_t) as tresp:
        tree = json.load(tresp)
        paths = [x['path'] for x in tree]
        print("Files in repo:", paths)

    # Let's inspect test files or main src files
    test_files = [p for p in paths if 'test' in p.lower() or 'spec' in p.lower()]
    for tf in test_files[:2]:
        encoded_path = urllib.parse.quote(tf, safe='')
        f_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/files/{encoded_path}/raw?ref=main'
        req_f = urllib.request.Request(f_url, headers={'PRIVATE-TOKEN': gl_token})
        try:
            with urllib.request.urlopen(req_f) as fresp:
                print(f"--- {tf} ---")
                print(fresp.read().decode('utf-8')[:800])
        except Exception as e:
            print(f"Error reading {tf}: {e}")
