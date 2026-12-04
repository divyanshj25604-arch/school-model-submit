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
        'title': 'Combining Two City Lists (UNION and UNION ALL)',
        'pgh': '0j7ivj6y1egm',
        'code': """SELECT city FROM customers
UNION ALL
SELECT city FROM customers WHERE referred_by IS NOT NULL;
"""
    },
    {
        'title': 'Accidental Cartesian Product',
        'pgh': 'v72dgxje7ldq',
        'code': """SELECT customer_name, account_type FROM customers, accounts;
"""
    },
    {
        'title': 'Listing Every Customer Including Those With No Account',
        'pgh': 'c1gyi3rg6hg6',
        'code': """SELECT c.customer_name, a.account_id, a.balance
FROM customers c
LEFT JOIN accounts a ON c.customer_id = a.customer_id
WHERE a.account_id IS NULL;
"""
    },
    {
        'title': 'Find Distinct Product Categories',
        'pgh': '85vhf7qbbv5n',
        'code': """SELECT DISTINCT category FROM Products;
"""
    },
    {
        'title': 'Customer Name Pattern Matching',
        'pgh': 'sito3gi27guo',
        'code': """SELECT customer_name FROM customers WHERE customer_name LIKE 'A%';
"""
    },
    {
        'title': 'Electronics Inventory Audit',
        'pgh': '300nscw14y14',
        'code': """SELECT product_name, category, price, stock FROM Products WHERE category = 'Electronics' AND price > 20000;
"""
    },
    {
        'title': 'Swiggy Restaurant Locator',
        'pgh': 'l3j97327v5g2',
        'code': """SELECT restaurant_name, city, cuisine, rating, cost_for_two FROM restaurants WHERE city = 'Bangalore' AND rating > 4.2;
"""
    },
    {
        'title': 'Scholarship Eligibility Checker',
        'pgh': 'l927e28p5x1c',
        'code': """SELECT student_name, department, score FROM students WHERE score >= 80 AND is_suspended = FALSE;
"""
    },
    {
        'title': 'E-commerce analysis',
        'pgh': 'uigysinzwjso',
        'code': """SELECT * FROM PRODUCTS WHERE product_name LIKE 'Apple%';
SELECT * FROM PRODUCTS WHERE product_name LIKE '%Pro';
SELECT * FROM PRODUCTS WHERE product_name LIKE '%Galaxy%';
SELECT * FROM PRODUCTS WHERE product_name LIKE '%Watch%';
SELECT * FROM PRODUCTS WHERE product_name LIKE '%Apple%';
"""
    },
    {
        'title': 'STUDENT_SCHOLARSHIP ANALYSIS',
        'pgh': 'rz4fojg5f5qj',
        'code': """SELECT * FROM STUDENT_SCHOLARSHIP WHERE marks > 80 AND attendance > 75;
SELECT * FROM STUDENT_SCHOLARSHIP WHERE marks > 90 OR attendance > 90;
SELECT student_name, marks FROM STUDENT_SCHOLARSHIP WHERE marks > 80 AND attendance > 75;
SELECT * FROM STUDENT_SCHOLARSHIP WHERE marks > 85 AND attendance > 80;
SELECT * FROM STUDENT_SCHOLARSHIP WHERE marks > 90 OR attendance > 85;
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

