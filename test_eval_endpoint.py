import os
import urllib.request, json

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}

# Let's inspect the network calls made by Newton School when user clicks "Submit" or "Run"
# Try:
# POST or PATCH to /api/v1/playground/project/h/{pgh}/?run_hidden_test_cases=true
pgh = "oj9owbt4kiok"

candidates = [
    (f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?run_hidden_test_cases=true", "PATCH", b'{}'),
    (f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true&run_hidden_test_cases=true", "PATCH", b'{}'),
    (f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/run_test_cases/", "POST", b'{}'),
    (f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/evaluate/", "POST", b'{}'),
    (f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/submit/", "POST", b'{}'),
]

for url, method, data in candidates:
    req = urllib.request.Request(url, data=data, headers=HEADERS, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            print(f"SUCCESS {method} {url}: status={resp.status}")
            print("  Body:", resp.read()[:200])
    except urllib.error.HTTPError as e:
        print(f"HTTPError {e.code} for {method} {url}")
    except Exception as e:
        print(f"Error {method} {url}: {e}")

