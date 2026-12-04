import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
USER = 'vanshikarajoria14'

courses = [
    ('DE Lab 1 - B', 'bbfp0ruoeruc'),
    ('DE - B', 'jdkhmuaug991'),
    ('AP Lab 1 - B', 'scys66qkt2cg'),
    ('AP - B', 'ua34nl30iono')
]

for name, cid in courses:
    req = urllib.request.Request(f'https://my.newtonschool.co/api/v1/course/{cid}/assignment/with_questions/?username={USER}')
    req.add_header('authorization', f'Bearer {TOKEN}')
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            asgs = data if isinstance(data, list) else data.get('results', data.get('assignments', []))
            total_q = 0
            solved_q = 0
            unsolved_list = []
            for asg in asgs:
                questions = asg.get('questions', [])
                for q in questions:
                    total_q += 1
                    status = q.get('status')
                    title = q.get('title')
                    qid = q.get('id')
                    pgh = q.get('playground_hash')
                    score = q.get('score', 0)
                    if status in ['ACCEPTED', 'SOLVED'] or (score is not None and score > 0):
                        solved_q += 1
                    else:
                        unsolved_list.append((asg.get('id'), qid, pgh, title))
            pct = (solved_q / total_q * 100) if total_q else 0
            print(f'{name}: {solved_q}/{total_q} ({pct:.2f}%)')
            if name == 'AP - B':
                print(f'Unsolved in AP - B ({len(unsolved_list)}):')
                for item in unsolved_list:
                    print(' ', item)
    except Exception as e:
        print(f'{name} error: {e}')
