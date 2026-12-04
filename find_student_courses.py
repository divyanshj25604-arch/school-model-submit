import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

endpoints = [
    "https://my.newtonschool.co/api/v1/course/all/",
    "https://my.newtonschool.co/api/v1/course/my-courses/",
    "https://my.newtonschool.co/api/v1/user/me/courses/",
    "https://my.newtonschool.co/api/v1/course/enrolled/",
    "https://my.newtonschool.co/api/v1/course/h/70hmqbf3t250/details/"
]

for ep in endpoints:
    req = urllib.request.Request(ep, headers=HEADERS)
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read().decode())
            print(f"SUCCESS {ep}:")
            print(str(data)[:300])
    except Exception as e:
        print(f"FAILED {ep}: {e}")

