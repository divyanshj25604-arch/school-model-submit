import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}

# Take an AP Lab question that had solution committed
# e.g. oj9owbt4kiok (Apply Middleware to a Specific Route)
# Let's inspect its build endpoint or how code-server interacts
pgh = "oj9owbt4kiok"

# Let's test triggering build with a payload:
# What if the body of PATCH needs something?
patch_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true"
payload = json.dumps({"is_evaluation_deferred": False}).encode()
req = urllib.request.Request(patch_url, data=payload, headers=HEADERS, method="PATCH")
with urllib.request.urlopen(req) as resp:
    res = json.load(resp)
    print("PATCH result build_status:", res.get("build_status"))

