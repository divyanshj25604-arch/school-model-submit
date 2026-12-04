import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {
    'Authorization': f'Bearer {TOKEN}',
    'Content-Type': 'application/json',
    'User-Agent': 'Mozilla/5.0'
}

pgh = 'ofe8w4vejacm'
code = """SELECT * FROM customers WHERE region IN ('Asia-Pacific', 'Middle East');
SELECT * FROM customers WHERE country IN ('Japan', 'India', 'China');
SELECT * FROM customers WHERE account_type IN ('Business', 'Enterprise');
SELECT * FROM customers WHERE region NOT IN ('North America', 'Europe');
"""

url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true"
payload = {
    "hash": pgh,
    "standard_input": None,
    "source_code": code,
    "language_id": 2004,
    "run_hidden_test": True,
    "showSubmissionTab": True,
    "is_force_save": True
}
req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=HEADERS, method="PATCH")
with urllib.request.urlopen(req, timeout=15) as resp:
    print("PATCH status:", resp.status)

for _ in range(8):
    time.sleep(2)
    sub_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/latest_submission/?username=sikunjyadav"
    req_s = urllib.request.Request(sub_url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req_s, timeout=10) as resp:
            d = json.load(resp)
            st = d.get("current_status")
            print("Status:", st, "passed:", d.get("number_of_test_cases_passing"))
            if st == 3:
                print("ACCEPTED!")
                break
            elif st is not None and st > 3:
                print("FAILED")
                break
    except Exception as e:
        print("Polling error:", e)
