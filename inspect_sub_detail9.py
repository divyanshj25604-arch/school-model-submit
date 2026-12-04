import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

asg_list = [
    ('uk82gbsc1tqa', 'SQL Subqueries, Non-Correlated Subqueries, Correlated Subqueries'),
    ('nwyh3k1cm0tx', 'SQL Window Functions, Introduction of Window Function'),
    ('litr7firhnwp', 'SQL Window Functions, Introduction of Window Function (Part 2)'),
    ('x5sgytio5mfv', 'SQL Grouping, SQL Conditional Logic'),
    ('k9tvroyil0ew', 'String Functions, Numeric Functions, Date Functions'),
    ('f5i3digpp4o5', 'String Functions, Numeric Functions, Date Functions (Part 2)')
]

for ash, atitle in asg_list:
    url = f'https://my.newtonschool.co/api/v2/course/h/b2dw0kdg00ss/assignment/all/?limit=50&offset=0'
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req) as resp:
        data = json.load(resp)
        asg = next((a for a in data.get('results', []) if a.get('hash') == ash), None)
        if asg:
            print(f"\n==================== ASG {ash}: {atitle} ====================")
            for q in asg.get('assignment_questions', []):
                qh = q.get('hash')
                print(f"  Q: {qh} | {q.get('question_title')}")
