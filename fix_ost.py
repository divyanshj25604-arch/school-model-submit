import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}

code = """SELECT DISTINCT city FROM customers;
SELECT DISTINCT city, state FROM customers;
SELECT COUNT(DISTINCT city) AS unique_city_count FROM customers;
SELECT DISTINCT membership FROM customers;"""

url = "https://my.newtonschool.co/api/v1/playground/coding/h/ostkhyo9a8vl/?run_hidden_test_cases=true"
payload = json.dumps({"source_code": code, "language_id": 2004}).encode()
req = urllib.request.Request(url, headers=HEADERS, data=payload, method="PATCH")
with urllib.request.urlopen(req) as resp:
    print("Submitted ostkhyo9a8vl")

time.sleep(3)
sub_url = "https://my.newtonschool.co/api/v1/playground/coding/h/ostkhyo9a8vl/latest_submission/?username=anshsinghofficial2005"
with urllib.request.urlopen(urllib.request.Request(sub_url, headers=HEADERS)) as resp:
    res = json.load(resp)
    print("Result:", res.get("wrong_submission"), res.get("submission_test_case_mappings"))

