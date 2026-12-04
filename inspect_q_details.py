import os
import json, urllib.request

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}"}

pgh = "sznijguhngu6"
pg_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/"
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    d = json.load(resp)
    aq = d.get('assignment_question', {})
    print("=== QUESTION TEXT ===")
    print(aq.get('question_text'))
    print("=== OUTPUT ===")
    print(aq.get('output'))
    print("=== INPUT ===")
    print(aq.get('input'))
    print("=== CODE TEMPLATE ===")
    print(d.get('code_template'))

