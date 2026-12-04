import os
import urllib.request, json

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}

# Let's inspect all passed questions across all assignments in AP - D and see when their builds ran
# Or inspect the API for running tests in edison / playground
pgh = "oj9owbt4kiok"

# Let's check:
# GET /api/v1/playground/project/h/{pgh}/build_status/
# GET /api/v1/playground/project/h/{pgh}/status/
# POST /api/v1/playground/project/h/{pgh}/build/
endpoints = [
    (f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/build_status/", "GET", None),
    (f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/testcase_output/", "GET", None),
    (f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/run_build/", "POST", b'{}'),
    (f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/trigger_build/", "POST", b'{}'),
    (f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/build/", "POST", b'{}'),
    (f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/execute/", "POST", b'{}'),
]

for url, method, data in endpoints:
    req = urllib.request.Request(url, data=data, headers=HEADERS, method=method)
    try:
        with urllib.request.urlopen(req) as resp:
            print(f"200 OK: {method} {url} -> {resp.read()[:100]}")
    except urllib.error.HTTPError as e:
        print(f"{e.code}: {method} {url}")
    except Exception as e:
        print(f"ERR: {method} {url} -> {e}")

