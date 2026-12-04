import os
import json
import urllib.request
import urllib.parse

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pghs = [
    ('Order Total Filter', 'b93em3nx9cms'),
    ('The Chat Hub: Setup & The Listener', 'jo4qqymx4421'),
    ('The Chat Hub: Capturing Terminal Input Once', 'inf2yn8omizb'),
    ('The Broken Counter (Memory Leak)', 'm2l4oid7y2bi'),
    ('Build Your Own REPL - II', '4mw5p5bvdvg7'),
    ('Student Registration Log File', 'bxn9k64pdvjd'),
]

for title, pgh in pghs:
    print('=' * 60)
    print(f'TITLE: {title} ({pgh})')
    pg = json.loads(urllib.request.urlopen(urllib.request.Request(f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/', headers=HEADERS)).read())
    print('DESC:', (pg.get('description') or '')[:400])
    gl_id = pg.get('git_lab_project_id')
    gl_tok = pg.get('access_token')
    tree = json.loads(urllib.request.urlopen(urllib.request.Request(f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/tree?recursive=true&per_page=100', headers={'PRIVATE-TOKEN': gl_tok})).read())
    paths = [t['path'] for t in tree if t['type'] == 'blob']
    print('FILES:', paths)
    # Check builds endpoint
    try:
        builds = json.loads(urllib.request.urlopen(urllib.request.Request(f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/build/', headers=HEADERS)).read())
        if isinstance(builds, dict) and 'results' in builds:
            b = builds['results'][0] if builds['results'] else None
        elif isinstance(builds, list):
            b = builds[0] if builds else None
        else:
            b = builds
        if b:
            print('LATEST BUILD:', {k: b.get(k) for k in ('status', 'result', 'error', 'test_case_results', 'output') if k in b})
    except Exception as e:
        print('BUILDS ERR:', e)
