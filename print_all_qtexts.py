import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}"}

with open("remaining_details.json") as f:
    items = json.load(f)

for item in items:
    pgh = item['pgh']
    pg_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/"
    try:
        with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
            d = json.load(resp)
            aq = d.get('assignment_question', {})
            print(f"=== {item['title']} (PGH: {pgh}) ===")
            print("Question Text:\n", aq.get('question_text'))
            print("Expected Output:\n", aq.get('output'))
            print("="*60)
    except Exception as e:
        print(f"Error {pgh}: {e}")
