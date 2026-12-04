import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pghs = [
    ('901aqv6rw5p7', 'Login api with protected middleware'),
    ('85s051btl8li', 'Prisma Seeding'),
    ('aajyvpbg45uc', 'Seeding - One-To-One Relationship')
]

for attempt in range(12):
    time.sleep(3)
    all_done = True
    print(f"--- Attempt {attempt + 1} ---")
    for pgh, title in pghs:
        sub_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/latest_submission/?username=vanshikarajoria14'
        req_s = urllib.request.Request(sub_url, headers=HEADERS)
        try:
            with urllib.request.urlopen(req_s) as resp:
                sub = json.load(resp)
                status = sub.get('build_status_text')
                passing = sub.get('number_of_test_cases_passing')
                total = sub.get('total_test_cases')
                print(f"  {title}: {status} ({passing}/{total})")
                if status == 'Pending':
                    all_done = False
                elif status == 'Failure':
                    tcs = sub.get('test_cases', [])
                    for tc in tcs:
                        if tc.get('status') == 'failed':
                            print(f"    Failed: {tc.get('title')}")
        except Exception as e:
            print(f"  {title} error: {e}")
            all_done = False
    if all_done:
        print("All builds finished!")
        break
