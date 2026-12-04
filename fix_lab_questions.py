import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}

# 1. Unique City Extraction (ostkhyo9a8vl, lang: 2004)
# 2. Common Students in Two Clubs (check pgh)
# 3. Multi-Clause: Scalar SELECT and Correlated WHERE (check pgh)

items = [
    ("ostkhyo9a8vl", 2004, "SELECT DISTINCT city FROM Customers;", "Unique City Extraction")
]

for pgh, lid, code, name in items:
    url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true"
    payload = json.dumps({"source_code": code, "language_id": lid}).encode()
    req = urllib.request.Request(url, headers=HEADERS, data=payload, method="PATCH")
    try:
        with urllib.request.urlopen(req) as resp:
            print("Submitted", name)
    except Exception as e:
        print(f"Error {name}: {e}")

