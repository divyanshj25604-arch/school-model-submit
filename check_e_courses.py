import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

courses = [
    ('DE Lab 1 - E', '1wqneet9et8v'),
    ('DE - E', 'b2dw0kdg00ss')
]

for name, cid in courses:
    asgs = []
    offset = 0
    limit = 50
    while True:
        url = f'https://my.newtonschool.co/api/v2/course/h/{cid}/assignment/all/?limit={limit}&offset={offset}'
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())
            results = data.get('results', [])
            asgs.extend(results)
            if not data.get('next'):
                break
            offset += limit

    tot = 0
    sol = 0
    unsolved = []
    for a in asgs:
        for q in a.get('assignment_questions', []):
            tot += 1
            is_s = (q.get('attempt_status') == 3) or (q.get('earned_points', 0) >= q.get('earnable_points', 1) and q.get('earnable_points', 1) > 0)
            if is_s:
                sol += 1
            else:
                unsolved.append({
                    'asg_hash': a.get('hash'),
                    'asg_title': a.get('title'),
                    'q_hash': q.get('hash'),
                    'q_title': q.get('question_title'),
                    'mapping_hash': q.get('assignment_course_user_question_mapping_hash')
                })

    pct = (sol / tot * 100) if tot else 0
    print(f'{name} ({cid}): {sol}/{tot} ({pct:.2f}%)')
    print(f'Unsolved in {name} ({len(unsolved)}):')
    for u in unsolved[:10]:
        print(' ', u['asg_title'], '->', u['q_hash'], u['q_title'])
    if len(unsolved) > 10:
        print(f'  ... and {len(unsolved)-10} more')
