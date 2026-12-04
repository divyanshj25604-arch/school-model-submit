import os
import json
import time
import urllib.request
import urllib.error

TOKEN = os.environ.get("NEWTON_TOKEN", "")
COURSE_HASH = '70hmqbf3t250'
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
        time.sleep(0.3)

    total_q = sum(a.get('total_question_count', 0) for a in all_assignments)
    solved_q = sum(a.get('completed_question_count', 0) for a in all_assignments)
    total_pts = sum((a.get('earned_points') or 0) for a in all_assignments)
    max_pts = sum((a.get('earnable_points') or 0) for a in all_assignments)
    print(f'Assignments: {len(all_assignments)}, Questions: {solved_q}/{total_q}, Points: {total_pts}/{max_pts}')

    unsolved = []
    for a in all_assignments:
        ahash = a.get('hash')
        atitle = a.get('title')
        c_q = a.get('completed_question_count', 0)
        t_q = a.get('total_question_count', 0)
        e_p = a.get('earned_points', 0)
        m_p = a.get('earnable_points', 0)
        print(f'  [{ahash}] {atitle} | {c_q}/{t_q} qs | {e_p}/{m_p} pts')
        # Fetch questions for this assignment if not 100%
        if c_q < t_q or (e_p or 0) < (m_p or 0):
            # Try assignment questions endpoint or check keys
            q_url = f'https://my.newtonschool.co/api/v2/course/h/{COURSE_HASH}/assignment/h/{ahash}/question/all/?limit=50&offset=0'
            try:
                q_data = get_json(q_url)
            except urllib.error.HTTPError as e:
                print(f'    Error fetching questions for {ahash}: {e}')
                continue
            for q in q_data.get('results', []):
                pts = q.get('points') or 0
                max_q_pts = q.get('max_achievable_points') or 0
                status = q.get('attempt_status')
                if pts < max_q_pts or status != 3:
                    pgh = q.get('playground_hash') or q.get('hash')
                    unsolved.append({
                        'assignment_hash': ahash,
                        'assignment_title': atitle,
                        'question_hash': q.get('hash'),
                        'pgh': pgh,
                        'title': q.get('title'),
                        'points': pts,
                        'max_achievable_points': max_q_pts,
                        'attempt_status': status,
                        'question_type': q.get('question_type'),
                    })
            time.sleep(0.3)

    print(f'\nTotal unsolved questions found: {len(unsolved)}')
    with open(f'unsolved_{COURSE_HASH}.json', 'w') as f:
        json.dump(unsolved, f, indent=2)

if __name__ == '__main__':
    main()
