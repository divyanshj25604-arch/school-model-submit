import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

asg_hashes = ['m7ze9o5m6b0x', 'azk3zmh99c44', 'u7qkvktf7izo', '74gaf7eez6dy']

for ash in asg_hashes:
    url = f'https://my.newtonschool.co/api/v2/course/h/1wqneet9et8v/assignment/h/{ash}/'
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.load(resp)
            print(f"\n==================== ASG {ash}: {data.get('title')} ====================")
            qs = data.get('assignment_questions', [])
            for q in qs:
                qh = q.get('hash')
                title = q.get('question_title')
                status = q.get('attempt_status')
                points = q.get('earned_points')
                print(f"Q: {qh} | {title} | Status: {status} | Points: {points}")
    except Exception as e:
        print(f"Error {ash}: {e}")
