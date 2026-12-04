import os
import json, urllib.request

with open("unsolved_bbfp0ruoeruc.json") as f:
    unsolved = json.load(f)

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}"}

for u in unsolved[:5]:
    asg_h = u["asg_hash"]
    qh = u["q_hash"]
    title = u["q_title"]
    url = f"https://my.newtonschool.co/api/v1/course/h/bbfp0ruoeruc/assignment/h/{asg_h}/question/h/{qh}/details/"
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
        d = json.load(resp)
        pgh = d.get("hash")
        pg_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/"
        with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp_pg:
            d_pg = json.load(resp_pg)
            lid = d_pg.get("language_id")
            ltext = d_pg.get("language_text")
            print(f"{title} -> lang: {lid} ({ltext}) | pgh: {pgh}")
