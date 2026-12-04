import os
import urllib.request, json, urllib.parse

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pgh = '901aqv6rw5p7'
url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
req = urllib.request.Request(url, headers=HEADERS)
with urllib.request.urlopen(req) as resp:
    pg = json.loads(resp.read().decode())
    gl_id = pg.get('git_lab_project_id')
    gl_token = pg.get('access_token')
    print("Question Text:\n", pg.get('assignment_question', {}).get('question_text'))

sub_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/latest_submission/?username=vanshikarajoria14'
req_s = urllib.request.Request(sub_url, headers=HEADERS)
try:
    with urllib.request.urlopen(req_s) as resp:
        sub = json.load(resp)
        print("Latest Sub:", sub.get('build_status_text'), sub.get('number_of_test_cases_passing'), "/", sub.get('total_test_cases'))
        print("Build output:\n", sub.get('build_output'))
except Exception as e:
    print("Error getting sub:", e)
