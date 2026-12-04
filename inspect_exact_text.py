import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pghs = [
    ('xtn2we7op4qx', 'Newton Bank CUSTOMERS'),
    ('t2ycy6w2j9yw', 'Customer_analysis'),
    ('xi3go8ux4km8', 'Analysts task'),
    ('r0v0ldi73ui6', 'Joining Customers to Their Accounts'),
    ('4vw1qvm4zyca', 'College - STUDENT TABLE'),
    ('jazn5pl41h91', 'Employee Performance Evaluation 1')
]

for pgh, title in pghs:
    url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/"
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req) as resp:
        d = json.load(resp)
        aq = d.get('assignment_question', {})
        print(f"\n==================== {title} ({pgh}) ====================")
        print("Tasks / Details:\n", aq.get('question_text'))
        print("Output:\n", aq.get('output'))
