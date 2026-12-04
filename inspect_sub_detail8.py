import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pghs = [
    ('licvtwyolmew', 'Swiggy Restaurant Locator'),
    ('st5q4w8hn20h', 'Scholarship Eligibility Checker'),
    ('cy6138nj272w', 'Mongo Optional')
]

for pgh, title in pghs:
    url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/"
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req) as resp:
        data = json.load(resp)
        aq = data.get('assignment_question', {})
        print(f"\n==================== {title} ({pgh}) ====================")
        print("=== Question Text ===")
        print(aq.get('question_text'))
        print("=== Output ===")
        print(aq.get('output'))
