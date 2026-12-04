import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

# Check course qnt3njhq6lct
req = urllib.request.Request('https://my.newtonschool.co/api/v2/course/h/qnt3njhq6lct/', headers=HEADERS)
try:
    with urllib.request.urlopen(req) as resp:
        print("Course details:\n", resp.read().decode()[:500])
except Exception as e:
    print("v2/course error:", e)

# Let's check sections or subjects or batches for qnt3njhq6lct
for ep in [
    'https://my.newtonschool.co/api/v1/course/h/qnt3njhq6lct/',
    'https://my.newtonschool.co/api/v1/course/h/qnt3njhq6lct/dashboard/',
    'https://my.newtonschool.co/api/v1/course/h/qnt3njhq6lct/tracks/',
    'https://my.newtonschool.co/api/v2/course/h/qnt3njhq6lct/semesters/',
    'https://my.newtonschool.co/api/v2/course/h/qnt3njhq6lct/subjects/',
    'https://my.newtonschool.co/api/v1/course/h/qnt3njhq6lct/user_batch/'
]:
    req = urllib.request.Request(ep, headers=HEADERS)
    try:
        with urllib.request.urlopen(req) as resp:
            print(f"SUCCESS: {ep}")
            print(" ", resp.read().decode()[:400])
    except Exception as e:
        print(f"FAILED: {ep} -> {e}")
