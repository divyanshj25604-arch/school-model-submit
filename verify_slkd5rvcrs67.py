import os
import json
import time
import urllib.request

TOKEN = os.environ.get("NEWTON_TOKEN", "")
COURSE_HASH = '70hmqbf3t250'
SUBJECT_HASH = 'slkd5rvcrs67'
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

def get_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode('utf-8'))

def main():
    all_assignments = []
    offset = 0
    while True:
        url = f'https://my.newtonschool.co/api/v2/course/h/{COURSE_HASH}/assignment/all/?limit=50&offset={offset}'
        data = get_json(url)
        results = data.get('results', [])
        all_assignments.extend(results)
        if not data.get('next') or not results:
            break
        offset += 50
        time.sleep(0.2)

    total_q = 0
    solved_q = 0
    earned = 0
    earnable = 0
    unsolved = []

    for a in all_assignments:
        if (a.get('course') or {}).get('hash') != SUBJECT_HASH:
            continue
        for q in a.get('assignment_questions', []):
            ep = q.get('earned_points') or 0
            mp = q.get('earnable_points') or 0
            total_q += 1
            earned += ep
            earnable += mp
            if ep >= mp and mp > 0:
                solved_q += 1
            else:
                unsolved.append({
                    'asg_title': a.get('title'),
                    'asg_hash': a.get('hash'),
                    'q_hash': q.get('hash'),
                    'q_title': q.get('question_title'),
                    'earned_points': ep,
                    'earnable_points': mp,
                    'attempt_status': q.get('attempt_status'),
                })

    pct = (earned * 100 / earnable) if earnable else 0
    print(f'Subject {SUBJECT_HASH}: {solved_q}/{total_q} questions solved | {earned}/{earnable} pts ({pct:.1f}%)')
    print(f'Remaining unsolved ({len(unsolved)}):')
    for u in unsolved:
        print(f"  - [{u['q_hash']}] {u['q_title']} ({u['earned_points']}/{u['earnable_points']} pts, status={u['attempt_status']})")

if __name__ == '__main__':
    main()
