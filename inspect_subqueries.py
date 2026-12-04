import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pghs = [
    ('n0it5480h5yk', 'BANK_ACCOUNTS 1'),
    ('364273zcf896', 'Average balance'),
    ('i410i46fauoa', 'BANK_ACCOUNTS 2')
]

for pgh, title in pghs:
    url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/"
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req) as resp:
        d = json.load(resp)
        aq = d.get('assignment_question', {})
        print(f"\n==================== {title} ({pgh}) ====================")
        print("Tasks:\n", aq.get('question_text'))
        print("Output:\n", aq.get('output'))
