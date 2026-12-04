import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

url = "https://my.newtonschool.co/api/v1/course/h/70hmqbf3t250/details/"
req = urllib.request.Request(url, headers=HEADERS)
with urllib.request.urlopen(req) as resp:
    data = json.loads(resp.read().decode())

def search_courses(obj):
    if isinstance(obj, dict):
        if 'title' in obj and 'hash' in obj:
            t = str(obj.get('title'))
            if any(k in t.lower() for k in ['data', 'de ', 'de lab', 'engineering', 'advanced programming', 'ap ']):
                print(f"Found course: {obj.get('hash')} -> {t}")
        for v in obj.values():
            search_courses(v)
    elif isinstance(obj, list):
        for item in obj:
            search_courses(item)

search_courses(data)

# Also let's check child courses
for c in data.get('child_courses', []):
    print("Child course:", c.get('hash'), c.get('title'))

# Also let's check learning_course_hashes from localStorage
hashes = ["ecvsqkxzykix", "qgucmot8w8ph", "4bo1lrkvcece", "mcrhe353d7ra", "vt08bls0iszg", "5trpze4s1h7h", "3ieo2i1sxmwl", "38u3obdkj7xz", "9moemhxh7zg6", "rcim3nf90cgq", "ydu8hhv9kdb8", "4lsd78ut6p4q", "43nfvo87sb8l", "bfl7elrndrhl", "ua34nl30iono", "jdkhmuaug991", "oj8zf6fxm7sf", "8u3wci3ccrbc", "bbfp0ruoeruc", "qozjz80ko60g", "scys66qkt2cg", "1fufqov74gs8"]

print("\n--- Checking learning_course_hashes ---")
for h in hashes:
    u = f"https://my.newtonschool.co/api/v1/course/h/{h}/details/"
    try:
        with urllib.request.urlopen(urllib.request.Request(u, headers=HEADERS)) as resp:
            cd = json.loads(resp.read().decode())
            print(f"{h}: {cd.get('title')}")
    except Exception as e:
        pass
