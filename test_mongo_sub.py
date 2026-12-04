import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}

with open("parsed_md_solutions.json") as f:
    sols = json.load(f)

# Total revenue for category
pgh = "sznijguhngu6"
code = sols.get("Total revenue for category")
print("Code:\n", code)

url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true"
payload = json.dumps({"source_code": code, "language_id": 2003}).encode()
req = urllib.request.Request(url, headers=HEADERS, data=payload, method="PATCH")
with urllib.request.urlopen(req) as resp:
    print("Submit response:", resp.status)

sub_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/latest_submission/?username=yrb1907"
for _ in range(10):
    time.sleep(2)
    with urllib.request.urlopen(urllib.request.Request(sub_url, headers=HEADERS)) as resp:
        res = json.load(resp)
        print("Polling:", res.get("current_status"), res.get("wrong_submission"), res.get("submission_test_case_mappings"))
        if res.get("status") != 5:
            break

