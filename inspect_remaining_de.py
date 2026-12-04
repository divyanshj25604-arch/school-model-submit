import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}
CID = "b2dw0kdg00ss"

with open("unsolved_de.json") as f:
    unsolved = json.load(f)

results = []
for u in unsolved:
    if u['q_hash'] == 'jjs3av8lnkev': # skip mongo optional
        continue
    asg_h = u['asg_hash']
    qh = u['q_hash']
    url = f"https://my.newtonschool.co/api/v1/course/h/{CID}/assignment/h/{asg_h}/question/h/{qh}/details/"
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req) as resp:
            d = json.load(resp)
            pgh = d.get('hash')
            pg_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/"
            with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp_pg:
                d_pg = json.load(resp_pg)
                aq = d_pg.get('assignment_question', {})
                results.append({
                    'asg_hash': asg_h,
                    'asg_title': u['asg_title'],
                    'q_hash': qh,
                    'pgh': pgh,
                    'title': aq.get('question_title'),
                    'description': aq.get('description'),
                    'output': aq.get('output'),
                    'input': aq.get('input')
                })
                print(f"Loaded: {u['asg_title']} -> {aq.get('question_title')} ({pgh})")
    except Exception as e:
        print(f"Error {qh}: {e}")

with open("remaining_details.json", "w") as f:
    json.dump(results, f, indent=2)

print(f"Total remaining dumped: {len(results)}")
