import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

# Let's check some of the playgrounds we triggered earlier in AP - D:
# e.g. [1/43] Application Log Manager (ouyhjine318k)
# [2/43] Student Course Registration System (f87ostc9uey7)
# [3/43] Order Processing System with Modules, Events and Streams (cnz009uq9zd5)
# [4/43] Implement Role-Based Access Control (39bm9vs4qlhr)
pghs = [
    ("Application Log Manager", "ouyhjine318k"),
    ("Student Course Registration System", "f87ostc9uey7"),
    ("Order Processing System", "cnz009uq9zd5"),
    ("Implement Role-Based Access Control", "39bm9vs4qlhr"),
    ("Fix a Broken HTTP Server", "o00sdj8ob02x"),
    ("Build a Basic HTTP Router", "e01if96u6cne")
]

for name, pgh in pghs:
    url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/"
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
        pg = json.load(resp)
        map_info = pg.get("assignment_course_user_question_mapping", {})
        print(f"{name}: all_test_case_passed={map_info.get('all_test_case_passed')}, max={map_info.get('max_test_case_passed')}")

