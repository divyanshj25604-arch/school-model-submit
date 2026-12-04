import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

asg_list = [
    ('uk82gbsc1tqa', ['c1tm7az6xqzv', '32f05k97m88v', '1fo8pyyvy62b', 'rvc9por5v68x', 'p6v3x51do6jj']),
    ('k9tvroyil0ew', ['pk1c7i2yw3x0', 'yq162wcelars', 'u20ypitehuhr']),
    ('f5i3digpp4o5', ['o8dhap6wh3bj', '0an8x2k26d7e', '8hyh6gfenk0i'])
]

for ash, qhs in asg_list:
    for qh in qhs:
        url = f'https://my.newtonschool.co/api/v1/course/h/b2dw0kdg00ss/assignment/h/{ash}/question/h/{qh}/details/'
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req) as resp:
            d = json.load(resp)
            pgh = d.get('hash')
            url_pg = f'https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/'
            with urllib.request.urlopen(urllib.request.Request(url_pg, headers=HEADERS)) as resp_pg:
                d_pg = json.load(resp_pg)
                aq = d_pg.get('assignment_question', {})
                print(f"\n==================== {aq.get('question_title')} ({pgh}) ====================")
                print("Question:\n", aq.get('question_text'))
                print("Output:\n", aq.get('output'))
