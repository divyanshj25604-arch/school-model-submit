import os
import urllib.request, json, sys

pgh = sys.argv[1]
TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}"}

pg_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/"
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp_pg:
    d = json.load(resp_pg)
    aq = d.get('assignment_question', {})
    print("TITLE:", aq.get('question_title'))
    print("QUESTION TEXT:\n", aq.get('question'))
    print("OUTPUT:\n", aq.get('output'))
    print("INPUT:\n", aq.get('input'))
    print("TEMPLATE:\n", d.get('code_template'))
