import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pghs = [
    ('901aqv6rw5p7', 'Login api with protected middleware'),
    ('85s051btl8li', 'Prisma Seeding'),
    ('aajyvpbg45uc', 'Seeding - One-To-One Relationship'),
    ('0jlw5k94928n', 'Implement Role-Based Access Control'),
    ('rbrhg9cx7614', 'One-to-Many: Author and Books'),
    ('11jyy24mpay2', 'Query Users with Their Posts')
]

for pgh, title in pghs:
    sub_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/latest_submission/?username=vanshikarajoria14'
    req_s = urllib.request.Request(sub_url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req_s) as resp:
            sub = json.load(resp)
            print(f"{title} ({pgh}): {sub.get('build_status_text')} ({sub.get('number_of_test_cases_passing')}/{sub.get('total_test_cases')})")
    except Exception as e:
        print(f"{title} error: {e}")
