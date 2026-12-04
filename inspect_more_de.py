import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pghs = [
    ('4551bfjones6', 'jjs3av8lnkev', 'Mongo Optional'),
    ('qep05lx50ktr', 'dihnrlbiy0zv', 'Combining Two City Lists (UNION and UNION ALL)'),
    ('qep05lx50ktr', 'j0aq1z1fll2g', 'Accidental Cartesian Product'),
    ('j8y74sxdrv76', 'nm2ef0lknhtd', 'Listing Every Customer Including Those With No Account'),
    ('isdaln0eusbg', 'pa8u9vybb047', 'Find Distinct Product Categories'),
    ('isdaln0eusbg', 'eybg4i4k9yks', 'Customer Name Pattern Matching'),
    ('isdaln0eusbg', 'll4qkfdf5pwn', 'Electronics Inventory Audit'),
    ('isdaln0eusbg', 'oo3tpx1wrlrd', 'Swiggy Restaurant Locator'),
    ('isdaln0eusbg', 'rcl0tejny2t9', 'Scholarship Eligibility Checker'),
    ('yc4cssawheix', 'zzodh5shh5cp', 'E-commerce analysis'),
    ('yc4cssawheix', 'iux0vwibwxf5', 'STUDENT_SCHOLARSHIP ANALYSIS')
]

for ash, qh, title in pghs:
    url = f'https://my.newtonschool.co/api/v1/course/h/b2dw0kdg00ss/assignment/h/{ash}/question/h/{qh}/details/'
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req) as resp:
        d = json.load(resp)
        pgh = d.get('hash')
        url_pg = f'https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/'
        with urllib.request.urlopen(urllib.request.Request(url_pg, headers=HEADERS)) as resp_pg:
            d_pg = json.load(resp_pg)
            aq = d_pg.get('assignment_question', {})
            print(f"\n==================== {title} ({pgh}) [lang {d_pg.get('language_id')}] ====================")
            print("Question:\n", aq.get('question_text'))
            print("Output:\n", aq.get('output'))
