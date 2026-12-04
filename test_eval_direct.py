import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}

pgh = "ez6ysr5i64ef"

# Let's check what Newton School frontend sends when running tests in Newton Box!
# Check endpoints under /api/v1/newton-box/
# Or under /api/v1/playground/
test_urls = [
    f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?run_test_cases=true",
    f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/run_all_test_cases/",
    f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/run_hidden_test_cases/",
    f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/testcase/",
    f"https://my.newtonschool.co/api/v1/newton-box/h/{pgh}/",
    f"https://my.newtonschool.co/api/v1/newton-box/h/{pgh}/run_test_cases/",
    f"https://my.newtonschool.co/api/v1/newton-box/project/h/{pgh}/",
    f"https://my.newtonschool.co/api/v1/project-playground/h/{pgh}/",
]

for u in test_urls:
    for method in ["GET", "POST"]:
        req = urllib.request.Request(u, data=b'{}' if method == "POST" else None, headers=HEADERS, method=method)
        try:
            with urllib.request.urlopen(req) as resp:
                print(f"[{method}] {u} -> {resp.status}")
                print("  ", resp.read()[:100])
        except urllib.error.HTTPError as e:
            if e.code != 404:
                print(f"[{method}] {u} -> {e.code}: {e.read()[:100]}")
        except Exception:
            pass

