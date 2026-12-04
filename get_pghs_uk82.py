import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

ash = 'uk82gbsc1tqa'
for qh in ['c1tm7az6xqzv', '32f05k97m88v', '1fo8pyyvy62b', 'rvc9por5v68x', 'p6v3x51do6jj']:
    url = f'https://my.newtonschool.co/api/v1/course/h/b2dw0kdg00ss/assignment/h/{ash}/question/h/{qh}/details/'
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
        d = json.load(resp)
        pgh = d.get('hash')
        url_pg = f'https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/'
        with urllib.request.urlopen(urllib.request.Request(url_pg, headers=HEADERS)) as resp_pg:
            d_pg = json.load(resp_pg)
            aq = d_pg.get('assignment_question', {})
            print(f"{qh} -> pgh: {pgh} | {aq.get('question_title')}")
            print("Output:\n", aq.get('output'))
