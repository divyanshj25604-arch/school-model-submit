import os
import json, urllib.request

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}"}

for pgh in ["sznijguhngu6", "1uq2o9pedjnq"]:
    pg_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/"
    with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
        d = json.load(resp)
        print("PGH:", pgh)
        for k in ["language_id", "language_text", "code_template", "standard_input", "type", "sub_type"]:
            print(" ", k, ":", d.get(k))
        aq = d.get('assignment_question', {})
        print("  title:", aq.get('question_title'))
        print("  question_text:\n", str(aq.get('question_text'))[:300])
        print("  output:\n", str(aq.get('output'))[:200])

