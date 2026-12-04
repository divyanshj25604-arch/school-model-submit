import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

# Check latest submission for "New Student in SchoolDB" (pk65te28aona)
pgh = "pk65te28aona"
sub_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/latest_submission/?username=anshsinghofficial2005"
with urllib.request.urlopen(urllib.request.Request(sub_url, headers=HEADERS)) as resp:
    res = json.load(resp)
    print("Latest submission keys:", res.keys())
    print("wrong_submission:", res.get("wrong_submission"))
    print("user_output:", res.get("user_output"))
    print("expected_output:", res.get("expected_output"))
    print("error:", res.get("error"))
    print("compiler_error:", res.get("compiler_error"))
    mappings = res.get("submission_test_case_mappings", [])
    print("submission_test_case_mappings count:", len(mappings))
    if mappings:
        m0 = mappings[0]
        print("m0 keys:", m0.keys())
        print("status:", m0.get("status"), m0.get("status_text"))
        print("user_output:", m0.get("user_output"))
        print("expected_output:", m0.get("expected_output"))
        print("error:", m0.get("error"))
        print("input:", m0.get("input"))

