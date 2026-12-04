import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

courses = [
    ('DE Lab 1 - B', 'bbfp0ruoeruc'),
    ('DE - B', 'jdkhmuaug991'),
    ('AP Lab 1 - B', 'scys66qkt2cg'),
    ('AP - B', 'ua34nl30iono')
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
                unsolved.append((a.get('assignment_hash'), q.get('question_hash'), q.get('title'), q.get('type')))

    pct = (sol / tot * 100) if tot else 0
    print(f'{name}: {sol}/{tot} ({pct:.2f}%)')
    if name == 'AP - B':
        print(f'Unsolved in AP - B ({len(unsolved)}):')
        for u in unsolved:
            print(' ', u)
