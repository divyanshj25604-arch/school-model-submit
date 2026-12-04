import os
import urllib.request, json, urllib.parse

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

# 1. Look at wachdekia4k0 question text completely
url = f'https://my.newtonschool.co/api/v1/playground/project/h/wachdekia4k0/'
req = urllib.request.Request(url, headers=HEADERS)
with urllib.request.urlopen(req) as resp:
    pg = json.loads(resp.read().decode())
    print("=== wachdekia4k0 Question Text ===")
    print(pg.get('assignment_question', {}).get('question_text'))

# 2. Look at 0jlw5k94928n middleware file
url = f'https://my.newtonschool.co/api/v1/playground/project/h/0jlw5k94928n/'
req = urllib.request.Request(url, headers=HEADERS)
with urllib.request.urlopen(req) as resp:
    pg = json.loads(resp.read().decode())
    gl_id = pg.get('git_lab_project_id')
    gl_token = pg.get('access_token')
    print("=== 0jlw5k94928n Question Text ===")
    print(pg.get('assignment_question', {}).get('question_text')[:1000])

f_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/files/src%2Fmiddleware%2Frbac.js/raw?ref=main'
req_f = urllib.request.Request(f_url, headers={'PRIVATE-TOKEN': gl_token})
try:
    with urllib.request.urlopen(req_f) as fresp:
        print("=== 0jlw5k94928n rbac.js ===")
        print(fresp.read().decode('utf-8'))
except Exception as e:
    print("Error reading rbac.js:", e)

