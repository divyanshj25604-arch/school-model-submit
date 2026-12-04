import os
import json, urllib.request

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}"}

with open("unsolved_bbfp0ruoeruc.json") as f:
    unsolved = json.load(f)

with open("parsed_md_solutions.json") as f:
    md_sols = json.load(f)

items = []
for u in unsolved:
    asg_h = u["asg_hash"]
    qh = u["q_hash"]
    title = u["q_title"]
    url = f"https://my.newtonschool.co/api/v1/course/h/bbfp0ruoeruc/assignment/h/{asg_h}/question/h/{qh}/details/"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
            d = json.load(resp)
            pgh = d.get("hash")
            pg_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/"
            with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp_pg:
                d_pg = json.load(resp_pg)
                aq = d_pg.get('assignment_question', {})
                items.append({
                    'asg_hash': asg_h,
                    'q_hash': qh,
                    'pgh': pgh,
                    'title': title,
                    'q_text': aq.get('question_text'),
                    'output': aq.get('output'),
                    'lid': d_pg.get('language_id'),
                    'md_code': md_sols.get(title)
                })
                print(f"Loaded: {title} | pgh: {pgh} | lid: {d_pg.get('language_id')} | has_md: {title in md_sols}")
    except Exception as e:
        print(f"Err {title}: {e}")

with open("lab_b_detailed_unsolved.json", "w") as f:
    json.dump(items, f, indent=2)

print(f"Total detailed dumped: {len(items)}")
