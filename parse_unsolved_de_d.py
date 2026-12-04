import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}"}
CID = "iwifu91eaccy"

with open(f"unsolved_{CID}.json") as f:
    unsolved = json.load(f)

print(f"Total unsolved in DE - D: {len(unsolved)}")
for i, u in enumerate(unsolved):
    asg_h = u['asg_hash']
    qh = u['q_hash']
    title = u['q_title']
    url = f"https://my.newtonschool.co/api/v1/course/h/{CID}/assignment/h/{asg_h}/question/h/{qh}/details/"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
            d = json.load(resp)
            pgh = d.get('hash')
            pg_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/"
            with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp_pg:
                d_pg = json.load(resp_pg)
                aq = d_pg.get('assignment_question', {})
                print(f"[{i+1}] {title} (pgh: {pgh}, lang: {d_pg.get('language_id')})")
                print("  Asg:", u['asg_title'])
                print("  Text:\n", str(aq.get('question_text'))[:250])
                print("  Output:\n", str(aq.get('output'))[:150])
                print("-" * 50)
    except Exception as e:
        print(f"Error {title}: {e}")

