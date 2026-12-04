import os
import json
import urllib.request

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

with open('de_lab_e_34.json') as f:
    qs = json.load(f)

idxs = [8, 9, 11, 12, 13, 15, 25, 27, 31, 32]
for i in idxs:
    q = qs[i]
    pgh = q['pgh']
    req = urllib.request.Request(f'https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/', headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as resp:
        d = json.loads(resp.read().decode('utf-8'))
    print(f'=== [{i}] {pgh} | {q["q_title"]} ===')
    print(d.get('question_text', '') or d.get('question', {}).get('question_text', ''))
    print('TESTCASES / OUTPUT:')
    for tc in d.get('testcase', [])[:1]:
        print('INPUT:', tc.get('input', ''))
        print('OUTPUT:', tc.get('output', ''))
    print()
