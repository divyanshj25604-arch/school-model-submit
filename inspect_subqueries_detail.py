import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pghs = [
    ('welwhjwwj4d8', 'ACCOUNTS 4'),
    ('h3ua4298x0ic', 'ACCOUNTS 5'),
    ('n0it5480h5yk', 'BANK_ACCOUNTS 1'),
    ('0b38oxsq2a7f', 'Average balance'),
    ('21p5c25tutf0', 'BANK_ACCOUNTS 2')
]

for pgh, title in pghs:
    url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/"
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
        d = json.load(resp)
        aq = d.get('assignment_question', {})
        print(f"\n==================== {title} ({pgh}) ====================")
        print("Tasks:\n", aq.get('question_text'))
        print("Output:\n", aq.get('output'))
