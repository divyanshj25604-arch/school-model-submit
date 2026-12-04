import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pghs = [
    ('3ryofau67c16', 'Customer Data Cleaning_'),
    ('4iod0v2c27aa', 'Product Rating Cleanup'),
    ('dgk0zto77l8e', 'NULL-safe Reporting System'),
    ('5yh86gbhzeie', 'Advanced Customer Search Report')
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
