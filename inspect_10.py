import os
import json
import urllib.request

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pghs = [
    (8, '9q4rw11n7bg9'),
    (9, '4xx2577occp6'),
    (11, 'q8zivlagwp24'),
    (12, '1w37hftnlozq'),
    (13, 'qdxjwpjfug4w'),
    (15, 'qha7n8wu8bw5'),
    (25, 'p64ndctekrd2'),
    (27, '4wm574xucykw'),
    (31, 'zkrzvy8ppmfy'),
    (32, 'yjmye2upnxxl'),
]

for idx, pgh in pghs:
    req = urllib.request.Request(f'https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/', headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as resp:
        d = json.loads(resp.read().decode('utf-8'))
    print(f'=== [{idx}] {pgh} ===')
    print('source_code:', repr(d.get('source_code')))
    tcs = d.get('test_cases') or d.get('testcase') or []
    print('test_cases count:', len(tcs))
    for tc in tcs[:1]:
        print('tc keys:', list(tc.keys()))
        print('tc expected:', repr(tc.get('output') or tc.get('expected_output')))
