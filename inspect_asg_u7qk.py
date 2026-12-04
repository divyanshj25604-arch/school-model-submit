import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

asg = 'u7qkvktf7izo'
q_hashes = [
    '70w56m02tn10', 'hlwmj3xtyqzy', 'zkpsamevx1m9', '5p1gnzn84t75',
    'qtnxrokak761', 'k2vhkhlst7n8', '2ejeu404lla7'
]

for qh in q_hashes:
    url = f'https://my.newtonschool.co/api/v1/course/h/1wqneet9et8v/assignment/h/{asg}/question/h/{qh}/details/'
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req) as resp:
        d = json.load(resp)
        pgh = d.get('hash')
        url_pg = f'https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/'
        with urllib.request.urlopen(urllib.request.Request(url_pg, headers=HEADERS)) as resp_pg:
            d_pg = json.load(resp_pg)
            aq = d_pg.get('assignment_question', {})
            print(f"\n==================== {aq.get('question_title')} ({pgh}) [lang {d_pg.get('language_id')}] ====================")
            print("Question:\n", aq.get('question_text')[:400])
            print("Output:\n", aq.get('output'))
