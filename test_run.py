import os
import urllib.request, json

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/json'}

pgh = "pk65te28aona" # New Student in SchoolDB
url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true"
payload = json.dumps({
    "source_code": "db.students.insertOne({ name: \"Amit\", age: 15, grade: \"10th\" });",
    "language_id": 2003
}).encode()

req = urllib.request.Request(url, data=payload, headers=HEADERS, method="PATCH")
with urllib.request.urlopen(req) as resp:
    res = json.load(resp)
    print("Keys in response:", res.keys())
    print("all_test_case_passed:", res.get("all_test_case_passed"))
    print("testcase_output:", res.get("testcase_output"))
    print("test_cases:", res.get("test_cases"))
    print("error:", res.get("error"))
    print("user_output:", res.get("user_output"))

