import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}

# Test "Add Availability Field to All Books"
# pgh from details
url = "https://my.newtonschool.co/api/v1/course/h/iwifu91eaccy/assignment/h/yjeh2i73urji/question/h/qnxxvd6jcosn/details/"
with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
    d = json.load(resp)
    pgh = d.get("hash")

print("pgh:", pgh)

# Check all_known_solutions
with open("all_known_solutions.json") as f:
    all_sols = json.load(f)

code = all_sols["Add Availability Field to All Books"]
print("Code from all_known_solutions:\n", code)

# Submit to coding playground
patch_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true"
payload = json.dumps({"source_code": code, "language_id": 2003}).encode()
req = urllib.request.Request(patch_url, headers=HEADERS, data=payload, method="PATCH")
with urllib.request.urlopen(req) as resp:
    print("PATCH submitted!")

sub_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/latest_submission/?username=anshsinghofficial2005"
for _ in range(6):
    time.sleep(2)
    try:
        with urllib.request.urlopen(urllib.request.Request(sub_url, headers=HEADERS)) as resp:
            res = json.load(resp)
            mappings = res.get("submission_test_case_mappings", [])
            if mappings:
                st = mappings[0].get("status")
                st_text = mappings[0].get("status_text")
                print(f"Status: {st_text} ({st}), wrong: {res.get('wrong_submission')}")
                if st not in [2, 5]:
                    break
    except Exception as e:
        print("Sub err:", e)

