import os
import urllib.request, json

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}

pgh = "oj9owbt4kiok"

# Let's test PATCH with execute=true or run_build=true
for q in ["create_and_run_build=true", "run_test_cases=true", "evaluate=true", "execute=true"]:
    url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?{q}"
    req = urllib.request.Request(url, data=b'{}', headers=HEADERS, method='PATCH')
    try:
        with urllib.request.urlopen(req) as resp:
            print(f"PATCH ?{q} -> {resp.status}")
    except Exception as e:
        print(f"Error {q}: {e}")

