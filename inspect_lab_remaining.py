import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

asg_list = [
    ('lpiq3x4ho1nh', ['1i26cb4k1izp']),
    ('74gaf7eez6dy', ['3pnwo3yon585', 'i0j8rrm9ypxt', 'pkga82xl8m7r', '67w3ggkel4km']),
    ('u7qkvktf7izo', ['70w56m02tn10', 'hlwmj3xtyqzy', 'zkpsamevx1m9', 'k2vhkhlst7n8', '2ejeu404lla7']),
    ('azk3zmh99c44', ['qah4utb0ytar', '7y4xc6yy6cei', 'igk8845l1pu8', 'mo502gdo19hc', 'pa5vs6p49344'])
]

for ash, qhs in asg_list:
    for qh in qhs:
        url = f'https://my.newtonschool.co/api/v1/course/h/1wqneet9et8v/assignment/h/{ash}/question/h/{qh}/details/'
        req = urllib.request.Request(url, headers=HEADERS)
        try:
            with urllib.request.urlopen(req) as resp:
                d = json.load(resp)
                pgh = d.get('hash')
                url_pg = f'https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/'
                with urllib.request.urlopen(urllib.request.Request(url_pg, headers=HEADERS)) as resp_pg:
                    d_pg = json.load(resp_pg)
                    aq = d_pg.get('assignment_question', {})
                    print(f"\n==================== {aq.get('question_title')} ({pgh}) ====================")
                    print("Question:\n", aq.get('question_text')[:400] if aq.get('question_text') else '')
                    print("Output:\n", aq.get('output'))
        except Exception as e:
            print(f"Error {ash} {qh}: {e}")
