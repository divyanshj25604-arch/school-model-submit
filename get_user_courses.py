import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

# Get user info
req = urllib.request.Request("https://my.newtonschool.co/api/v1/user/me/", headers=HEADERS)
try:
    with urllib.request.urlopen(req) as resp:
        print("User me:", resp.read().decode())
except Exception as e:
    print("User me err:", e)

# Get courses
req2 = urllib.request.Request("https://my.newtonschool.co/api/v1/user/courses/", headers=HEADERS)
try:
    with urllib.request.urlopen(req2) as resp:
        courses = json.loads(resp.read().decode())
        print(f"Total courses: {len(courses)}")
        for c in courses:
            print("Course:", c.get("hash"), c.get("title"))
except Exception as e:
    print("Courses err:", e)

