import os
import urllib.request, json

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}

# Let's test a DE question playground: pk65te28aona (New Student in SchoolDB)
pgh = "pk65te28aona"

# What query parameters or endpoints exist for coding playground?
# Usually PATCH /api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true
# Let's test PATCH without any query param vs with query params:
code = """db.students.insertOne({ name: "Amit", age: 15, grade: "10th" });
db.students.find();"""

url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true"
payload = json.dumps({"source_code": code, "language_id": 2003}).encode()
req = urllib.request.Request(url, data=payload, headers=HEADERS, method="PATCH")
try:
    with urllib.request.urlopen(req) as resp:
        res = json.load(resp)
        print("Response keys:", res.keys())
        print("all_test_case_passed:", res.get("all_test_case_passed"))
        print("assignment_course_user_question_mapping:", res.get("assignment_course_user_question_mapping"))
        print("testcase_output:", res.get("testcase_output"))
        print("error:", res.get("error"))
        print("compiler_output:", res.get("compiler_output"))
except urllib.error.HTTPError as e:
    print(f"HTTPError: {e.code} - {e.read().decode()[:200]}")

