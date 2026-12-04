import os
import urllib.request, json

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}

pgh = "oj9owbt4kiok"

# Let's see what happens when we do:
# PATCH /api/v1/playground/project/h/{pgh}/?create_and_run_build=true
url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true"
req = urllib.request.Request(url, data=b'{}', headers=HEADERS, method='PATCH')
try:
    with urllib.request.urlopen(req) as resp:
        res = json.load(resp)
        print("PATCH response keys:", res.keys())
        print("build_status:", res.get("build_status"))
        print("builds:", res.get("builds"))
        print("last_saved_at:", res.get("last_saved_at"))
except Exception as e:
    print("Error:", e)

# Also check builds API endpoint:
builds_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/build/"
try:
    with urllib.request.urlopen(urllib.request.Request(builds_url, headers=HEADERS)) as resp:
        print("Build list:", json.load(resp))
except Exception as e:
    print("Builds endpoint error:", e)

