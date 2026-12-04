import os
import json
import time
import urllib.request
from collections import defaultdict

TOKEN = os.environ.get("NEWTON_TOKEN", "")
COURSE_HASH = '70hmqbf3t250'
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

def get_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode('utf-8'))

def main():
    # Check course details / subjects if any
    try:
        c_info = get_json(f'https://my.newtonschool.co/api/v2/course/h/{COURSE_HASH}/')
        print('Course title:', c_info.get('title'))
        for k in ('subjects', 'course_subjects', 'children', 'sub_courses'):
            if k in c_info:
                print(k, ':', json.dumps(c_info[k], indent=2)[:1000])
    except Exception as e:
        print('Course info error:', e)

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

    by_course = defaultdict(lambda: {'title': '', 'total_q': 0, 'solved_q': 0, 'earned': 0, 'earnable': 0, 'unsolved': []})
    for a in all_assignments:
        c = a.get('course') or {}
        ch = c.get('hash', 'unknown')
        by_course[ch]['title'] = c.get('title', '')
        for q in a.get('assignment_questions', []):
            ep = q.get('earned_points') or 0
            mp = q.get('earnable_points') or 0
            st = q.get('attempt_status')
            by_course[ch]['total_q'] += 1
            by_course[ch]['earned'] += ep
            by_course[ch]['earnable'] += mp
            if ep >= mp and mp > 0 and st == 3:
                by_course[ch]['solved_q'] += 1
            elif ep >= mp and mp > 0:
                by_course[ch]['solved_q'] += 1
            else:
                by_course[ch]['unsolved'].append({
                    'assignment_hash': a.get('hash'),
                    'assignment_title': a.get('title'),
                    'course_hash': ch,
                    'question_hash': q.get('hash'),
                    'question_title': q.get('question_title'),
                    'earned_points': ep,
                    'earnable_points': mp,
                    'attempt_status': st,
                })

    print(f'\nTotal assignments: {len(all_assignments)}')
    tot_q = sum(v['total_q'] for v in by_course.values())
    sol_q = sum(v['solved_q'] for v in by_course.values())
    tot_e = sum(v['earned'] for v in by_course.values())
    tot_m = sum(v['earnable'] for v in by_course.values())
    print(f'Overall: {sol_q}/{tot_q} questions ({sol_q*100/tot_q:.1f}%), {tot_e}/{tot_m} pts ({tot_e*100/tot_m:.1f}%)')
    print('\nBreakdown by sub-course:')
    for ch, v in by_course.items():
        pct = (v['earned'] * 100 / v['earnable']) if v['earnable'] else 0
        print(f"  [{ch}] {v['title']} -> {v['solved_q']}/{v['total_q']} qs | {v['earned']}/{v['earnable']} pts ({pct:.1f}%) | unsolved={len(v['unsolved'])}")

    with open(f'unsolved_{COURSE_HASH}.json', 'w') as f:
        json.dump(by_course, f, indent=2)

if __name__ == '__main__':
    main()
