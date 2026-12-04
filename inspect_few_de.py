import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

asg_list = [
    ('qdm5aqvyfsdn', ['3c6518t92bel', 'qogn9li1qw20', 'r4o5rcojvjyy']),
    ('qep05lx50ktr', ['dihnrlbiy0zv', 'j0aq1z1fll2g']),
    ('j8y74sxdrv76', ['cucu0r2ib004', 'nm2ef0lknhtd']),
    ('isdaln0eusbg', ['pa8u9vybb047', 'eybg4i4k9yks', 'll4qkfdf5pwn', 'oo3tpx1wrlrd', 'rcl0tejny2t9']),
    ('yc4cssawheix', ['7kp681mkhgfz', 'zzodh5shh5cp', 'jmi3gxf4juri', 'iux0vwibwxf5'])
]

for ash, qhs in asg_list:
    for qh in qhs:
        url = f'https://my.newtonschool.co/api/v1/course/h/b2dw0kdg00ss/assignment/h/{ash}/question/h/{qh}/details/'
        req = urllib.request.Request(url, headers=HEADERS)
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                d = json.load(resp)
                pgh = d.get('hash')
                url_pg = f'https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/'
                with urllib.request.urlopen(urllib.request.Request(url_pg, headers=HEADERS), timeout=10) as resp_pg:
                    d_pg = json.load(resp_pg)
                    aq = d_pg.get('assignment_question', {})
                    print(f"\n==================== {aq.get('question_title')} ({pgh}) [lang {d_pg.get('language_id')}] ====================")
                    print("Question:\n", aq.get('question_text')[:350] if aq.get('question_text') else '')
                    print("Output:\n", aq.get('output'))
        except Exception as e:
            print(f"Error {ash} {qh}: {e}")
