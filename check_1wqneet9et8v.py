import os
import json
import urllib.request

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

def get_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode('utf-8'))

data = get_json('https://my.newtonschool.co/api/v2/course/h/1wqneet9et8v/assignment/all/?limit=50&offset=0')
assignments = data.get('results', [])
print('Assignment keys:', list(assignments[0].keys()))
total_q = sum(a.get('total_question_count', 0) for a in assignments)
solved_q = sum(a.get('completed_question_count', 0) for a in assignments)
print('Counts from assignment/all:', solved_q, '/', total_q)
for a in assignments:
    print(a.get('hash'), a.get('title')[:40], a.get('completed_question_count'), '/', a.get('total_question_count'), a.get('earned_points'), '/', a.get('earnable_points'))

with open('de_lab_e_34.json') as f:
    qs = json.load(f)

print('\nChecking 34 pghs:')
passed = 0
failed = []
for i, q in enumerate(qs):
    pgh = q['pgh']
    d = get_json(f'https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/')
    ac = d.get('assignment_course_user_question_mapping') or {}
    pts = ac.get('points', 0) or 0
    max_pts = ac.get('max_achievable_points', 1) or 1
    ok = pts >= max_pts and max_pts > 0
    if ok:
        passed += 1
    else:
        failed.append((i, pgh, q.get('q_title'), pts, max_pts))
print(f'34-batch: {passed}/34 passed')
for f_item in failed:
    print(' FAIL:', f_item)
