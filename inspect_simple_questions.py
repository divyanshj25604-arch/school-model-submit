import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

asg = 'azk3zmh99c44'
pghs = [
    ('5bwp6s2he95z', 'Basic Employee Retrieval'),
    ('81exgfht3r92', 'Admission Eligibility Checker'),
    ('o37n731bbctm', 'Product Search by Name'),
    ('mql0mt8k2x17', 'Unique City Extraction'),
    ('ciiexsfonozn', 'Student Record Filtering')
]

for qh, name in pghs:
    url = f'https://my.newtonschool.co/api/v1/course/h/1wqneet9et8v/assignment/h/{asg}/question/h/{qh}/details/'
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req) as resp:
        d = json.load(resp)
        pgh = d.get('hash')
        url_pg = f'https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/'
        with urllib.request.urlopen(urllib.request.Request(url_pg, headers=HEADERS)) as resp_pg:
            d_pg = json.load(resp_pg)
            aq = d_pg.get('assignment_question', {})
            print(f"\n==================== {name} ({pgh}) ====================")
            print("Question:\n", aq.get('question_text'))
            print("Output:\n", aq.get('output'))
