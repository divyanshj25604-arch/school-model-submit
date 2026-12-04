import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pghs = [
    ('Hit Counter', '4oisryu7a5mf'),
    ('Dynamic Route Calculator', '1q7f85mmwbr9'),
    ('The Canteen Analytics API', '60ed0isrbe2d')
]

for name, pgh in pghs:
    print(f"\n==================== {name} ({pgh}) ====================")
    req = urllib.request.Request(f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/', headers=HEADERS)
    with urllib.request.urlopen(req) as resp:
        pg = json.load(resp)
        print("Text:", pg['assignment_question']['question_text'][:300])
        print("Tests:", pg['assignment_question']['assignment_question_project_playground_mappings'])
        up = pg.get('upstream_project_playground', {})
        print("Upstream:", up)
