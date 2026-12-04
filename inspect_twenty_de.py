import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

asg_list = [
    ('4551bfjones6', ['jjs3av8lnkev']),
    ('qdm5aqvyfsdn', ['3c6518t92bel', 'qogn9li1qw20', 'r4o5rcojvjyy']),
    ('qep05lx50ktr', ['dihnrlbiy0zv', 'j0aq1z1fll2g']),
    ('j8y74sxdrv76', ['cucu0r2ib004', 'nm2ef0lknhtd']),
    ('uk82gbsc1tqa', ['c1tm7az6xqzv', '32f05k97m88v', '1fo8pyyvy62b', 'rvc9por5v68x', 'p6v3x51do6jj']),
    ('nwyh3k1cm0tx', ['0rh737wal55u', '6g42v2n620wz', '270kaexscx0a', '4wyv8u73s4lm']),
    ('litr7firhnwp', ['2fxewrprmdci', 'p25nku71il4g', 'r3gst06oqrlq', 'jm47i894peng']),
    ('x5sgytio5mfv', ['llz2x7setqx6', 'bp80idps2bvv', '5ms4ein4m93n', 'wk57zavjnuf7']),
    ('k9tvroyil0ew', ['pk1c7i2yw3x0', 'yq162wcelars', 'u20ypitehuhr']),
    ('f5i3digpp4o5', ['o8dhap6wh3bj', '0an8x2k26d7e', '8hyh6gfenk0i']),
    ('isdaln0eusbg', ['pa8u9vybb047', 'eybg4i4k9yks', 'll4qkfdf5pwn', 'oo3tpx1wrlrd', 'rcl0tejny2t9']),
    ('yc4cssawheix', ['7kp681mkhgfz', 'zzodh5shh5cp', 'jmi3gxf4juri', 'iux0vwibwxf5'])
]

with open("/tmp/de_questions.txt", "w") as out:
    for ash, qhs in asg_list:
        for qh in qhs:
            url = f'https://my.newtonschool.co/api/v1/course/h/b2dw0kdg00ss/assignment/h/{ash}/question/h/{qh}/details/'
            req = urllib.request.Request(url, headers=HEADERS)
            try:
                with urllib.request.urlopen(req) as resp:
                    d = json.load(resp)
                    pgh = d.get('hash')
                    url_pg = f'https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/'
                    with urllib.request.urlopen(urllib.request.Request(url_pg, headers=HEADERS)) as resp_pg:
                        d_pg = json.load(resp_pg)
                        aq = d_pg.get('assignment_question', {})
                        out.write(f"\n==================== {aq.get('question_title')} ({pgh}) [lang {d_pg.get('language_id')}] ====================\n")
                        out.write(f"Question:\n{aq.get('question_text')}\n")
                        out.write(f"Output:\n{aq.get('output')}\n")
            except Exception as e:
                out.write(f"Error {ash} {qh}: {e}\n")

print("Done dumping DE questions to /tmp/de_questions.txt")
