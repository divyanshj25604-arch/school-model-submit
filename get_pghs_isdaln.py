import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

ash = 'isdaln0eusbg'
for qh in ['pa8u9vybb047', 'eybg4i4k9yks', 'll4qkfdf5pwn', 'oo3tpx1wrlrd', 'rcl0tejny2t9']:
    url = f'https://my.newtonschool.co/api/v1/course/h/b2dw0kdg00ss/assignment/h/{ash}/question/h/{qh}/details/'
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
        d = json.load(resp)
        pgh = d.get('hash')
        url_pg = f'https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/'
        with urllib.request.urlopen(urllib.request.Request(url_pg, headers=HEADERS)) as resp_pg:
            d_pg = json.load(resp_pg)
            aq = d_pg.get('assignment_question', {})
            print(f"{qh} -> pgh: {pgh} | {aq.get('question_title')}")
