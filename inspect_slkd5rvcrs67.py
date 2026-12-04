import os
import json
import time
import urllib.request

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

with open('unsolved_70hmqbf3t250.json') as f:
    by_course = json.load(f)

unsolved = by_course['slkd5rvcrs67']['unsolved']
print(f'Unsolved in slkd5rvcrs67: {len(unsolved)}')

details_list = []
for i, u in enumerate(unsolved):
    ch = u['course_hash']
    ah = u['assignment_hash']
    qh = u['question_hash']
    url = f'https://my.newtonschool.co/api/v1/course/h/{ch}/assignment/h/{ah}/question/h/{qh}/details/'
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=30) as resp:
            d = json.load(resp)
        u['pgh'] = d.get('hash')
        u['type'] = d.get('type')
        print(f"[{i+1}/{len(unsolved)}] {u['question_title']} | type={u['type']} | pgh={u['pgh']} | pts={u['earned_points']}/{u['earnable_points']}")
    except Exception as e:
        print(f"[{i+1}/{len(unsolved)}] ERROR {u['question_title']}: {e}")
    details_list.append(u)
    time.sleep(0.2)

with open('unsolved_slkd5rvcrs67.json', 'w') as f:
    json.dump(details_list, f, indent=2)
