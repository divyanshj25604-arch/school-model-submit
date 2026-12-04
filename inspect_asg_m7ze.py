import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

asg = 'm7ze9o5m6b0x'
q_hashes = ['2bf6bx6rsnsa', 'cjseepit0k8h', 'y89nrt7tg39z', 'nmy8s8dsqnm7', '8vq79m506qr8', 'id9niemnrnpt']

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
            print("Question:\n", aq.get('question_text'))
            print("Output:\n", aq.get('output'))
