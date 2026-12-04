import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pghs = [
    ('dihnrlbiy0zv', 'qep05lx50ktr', 'Combining Two City Lists (UNION and UNION ALL)'),
    ('j0aq1z1fll2g', 'qep05lx50ktr', 'Accidental Cartesian Product'),
    ('nm2ef0lknhtd', 'j8y74sxdrv76', 'Listing Every Customer Including Those With No Account')
]

for qh, ash, title in pghs:
    url = f'https://my.newtonschool.co/api/v1/course/h/b2dw0kdg00ss/assignment/h/{ash}/question/h/{qh}/details/'
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req) as resp:
        d = json.load(resp)
        pgh = d.get('hash')
        url_pg = f'https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/'
        with urllib.request.urlopen(urllib.request.Request(url_pg, headers=HEADERS)) as resp_pg:
            d_pg = json.load(resp_pg)
            aq = d_pg.get('assignment_question', {})
            print(f"\n==================== {title} ({pgh}) ====================")
            print("Tasks:\n", aq.get('question_text'))
            print("Output:\n", aq.get('output'))
