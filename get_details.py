import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}
cid = 'ua34nl30iono'

unsolved_tuples = [
    ('v8c2tzp1qpjk', '794l71zec3im'),
    ('v8c2tzp1qpjk', 'gfmwudfgzsko'),
    ('vdk3nzdwhlu0', 'v941h3xp96o4'),
    ('uppn1fgyi0nx', 'gfmwudfgzsko'),
    ('dnc8mx1invnb', 'yfb5dr63o4o2'),
    ('dnc8mx1invnb', '6od3mmxziqd9'),
    ('dnc8mx1invnb', 'lh7andybfm6f'),
    ('dnc8mx1invnb', 'jh94to8mpxj9'),
    ('ek9xn3i5fmsu', 'snebnci1xrig')
]

for asg, qh in unsolved_tuples:
    url = f'https://my.newtonschool.co/api/v1/course/h/{cid}/assignment/h/{asg}/question/h/{qh}/details/'
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req) as resp:
            d = json.load(resp)
            pgh = d.get('hash')
            q_type = d.get('type')
            print(f"ASG: {asg} | Q: {qh} | Type: {q_type} | PGH: {pgh}")
            
            # Fetch playground details
            if q_type == 'CODING':
                url_pg = f'https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/'
                with urllib.request.urlopen(urllib.request.Request(url_pg, headers=HEADERS)) as resp_pg:
                    d_pg = json.load(resp_pg)
                    aq = d_pg.get('assignment_question', {})
                    print(f"  Title: {aq.get('question_title')}")
                    print(f"  Language: {d_pg.get('language_id')}")
            else:
                url_prj = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
                with urllib.request.urlopen(urllib.request.Request(url_prj, headers=HEADERS)) as resp_prj:
                    d_prj = json.load(resp_prj)
                    aq = d_prj.get('assignment_question', {})
                    print(f"  Title: {aq.get('question_title')}")
                    print(f"  GitLab ID: {d_prj.get('git_lab_project_id')}")
    except Exception as e:
        print(f"Error fetching {asg} {qh}: {e}")
