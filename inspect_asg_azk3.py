import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

asg = 'azk3zmh99c44'
q_hashes = [
    'ciiexsfonozn', '7y4xc6yy6cei', 'mql0mt8k2x17', 'qah4utb0ytar',
    'o37n731bbctm', '5bwp6s2he95z', '81exgfht3r92', 'igk8845l1pu8',
    'mo502gdo19hc', 'pa5vs6p49344'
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
