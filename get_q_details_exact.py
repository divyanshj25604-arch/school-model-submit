import os
import urllib.request, json, sys

pghs = sys.argv[1:]
TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}"}

for pgh in pghs:
    pg_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/"
    with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
        d = json.load(resp)
        aq = d.get('assignment_question', {})
        print(f"==================== {pgh}: {aq.get('question_title')} ====================")
        print("QUESTION TEXT:\n", aq.get('question_text'))
        print("OUTPUT:\n", aq.get('output'))
