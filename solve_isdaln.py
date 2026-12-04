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
        'title': 'Find Distinct Product Categories',
        'pgh': 'mns13haiez7h',
        'code': """SELECT DISTINCT category FROM Products;
"""
    },
    {
        'title': 'Customer Name Pattern Matching',
        'pgh': 'sito3gi27guo',
        'code': """SELECT customer_name FROM customers WHERE customer_name LIKE 'A%' OR customer_name LIKE 'a%';
"""
    },
    {
        'title': 'Electronics Inventory Audit',
        'pgh': '5pfgjzw4bxst',
        'code': """SELECT product_name, category, price, stock FROM Products WHERE category = 'Electronics' AND price > 20000;
"""
    },
    {
        'title': 'Swiggy Restaurant Locator',
        'pgh': 'licvtwyolmew',
        'code': """SELECT restaurant_name, city, cuisine, rating, cost_for_two FROM restaurants WHERE city = 'Bangalore' AND rating > 4.2;
"""
    },
    {
        'title': 'Scholarship Eligibility Checker',
        'pgh': 'st5q4w8hn20h',
        'code': """SELECT student_name, department, score FROM students WHERE score >= 80 AND is_suspended = FALSE;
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
                    print(f"FAILED {title}: status={st}")
                    return False
        except Exception:
            pass
    print(f"TIMEOUT: {title}")
    return False

for t in tasks:
    submit(t['pgh'], t['code'], t['title'])
    time.sleep(1)

