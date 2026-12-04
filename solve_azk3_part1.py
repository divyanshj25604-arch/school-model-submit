import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {
    'Authorization': f'Bearer {TOKEN}',
    'Content-Type': 'application/json',
    'User-Agent': 'Mozilla/5.0'
}

tasks = [
    {
        'title': 'Basic Employee Retrieval',
        'pgh': '6yylsdc71tcm',
        'code': """SELECT first_name || ' ' || last_name AS full_name, job_title, salary FROM employees;
SELECT * FROM employees;
SELECT emp_id AS "Employee ID", email AS "Email Address", department AS "Department Name" FROM employees;
"""
    },
    {
        'title': 'Admission Eligibility Checker',
        'pgh': 'fwk8e9rx53ub',
        'code': """SELECT * FROM applicants WHERE gpa >= 3.7 AND entrance_score >= 85;
SELECT * FROM applicants WHERE gpa >= 3.0 AND entrance_score >= 70 AND age BETWEEN 17 AND 22;
SELECT * FROM applicants WHERE (gpa >= 2.8 OR entrance_score >= 75) AND status = 'Pending';
SELECT * FROM applicants WHERE status != 'Pending' AND gpa > 3.5;
SELECT * FROM applicants WHERE preferred_major IN ('Computer Science', 'Engineering') AND gpa >= 3.0;
"""
    },
    {
        'title': 'Product Search by Name',
        'pgh': 'goxc73f360i4',
        'code': """SELECT * FROM products WHERE product_name LIKE '%Samsung%';
SELECT * FROM products WHERE product_name LIKE 'Apple%';
SELECT * FROM products WHERE product_name LIKE '%Laptop';
SELECT * FROM products WHERE category = 'Audio' AND product_name LIKE '%Headphones%';
"""
    },
    {
        'title': 'Unique City Extraction',
        'pgh': 'qkghq9w2b0z0',
        'code': """SELECT DISTINCT city FROM customers;
SELECT DISTINCT city, state FROM customers;
SELECT COUNT(DISTINCT city) AS unique_city_count FROM customers;
SELECT DISTINCT membership FROM customers;
"""
    },
    {
        'title': 'Student Record Filtering',
        'pgh': 'a9bgnpcta3vp',
        'code': """SELECT * FROM students WHERE gpa >= 3.5;
SELECT * FROM students WHERE enrollment_year < 2022 AND status = 'Active';
SELECT * FROM students WHERE credits > 60 AND gpa < 3.0;
SELECT * FROM students WHERE status != 'Active';
"""
    }
]

def submit(pgh, code, title):
    url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true"
    payload = {
        "hash": pgh,
        "standard_input": None,
        "source_code": code,
        "language_id": 2004,
        "run_hidden_test": True,
        "showSubmissionTab": True,
        "is_force_save": True
    }
    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"), headers=HEADERS, method="PATCH")
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            pass
    except Exception as e:
        print(f"Error submitting {title}: {e}")
        return False
    
    for _ in range(8):
        time.sleep(2)
        sub_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/latest_submission/?username=sikunjyadav"
        req_s = urllib.request.Request(sub_url, headers=HEADERS)
        try:
            with urllib.request.urlopen(req_s, timeout=10) as resp:
                d = json.load(resp)
                st = d.get("current_status")
                if st == 3:
                    print(f"ACCEPTED: {title}")
                    return True
                elif st is not None and st > 3:
                    print(f"FAILED {title}: compile={d.get('compile_error')} runtime={d.get('runtime_error')}")
                    return False
        except Exception:
            pass
    print(f"TIMEOUT: {title}")
    return False

for t in tasks:
    submit(t['pgh'], t['code'], t['title'])
    time.sleep(1)

