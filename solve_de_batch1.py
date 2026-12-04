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
        'title': 'Newton Bank CUSTOMERS',
        'pgh': 'xtn2we7op4qx',
        'code': """SELECT c.customer_name, r.customer_name AS referrer_name
FROM customers c
JOIN customers r ON c.referred_by = r.customer_id;
"""
    },
    {
        'title': 'Customer_analysis',
        'pgh': 't2ycy6w2j9yw',
        'code': """SELECT customer_name FROM customers WHERE city = 'Mumbai'
INTERSECT
SELECT c.customer_name FROM customers c JOIN accounts a ON c.customer_id = a.customer_id;
"""
    },
    {
        'title': 'Analysts task',
        'pgh': 'xi3go8ux4km8',
        'code': """SELECT c.customer_name, a.account_id, a.balance
FROM customers c
LEFT JOIN accounts a ON c.customer_id = a.customer_id AND a.balance > 50000;

SELECT c.customer_name, a.account_id, a.balance
FROM customers c
LEFT JOIN accounts a ON c.customer_id = a.customer_id
WHERE a.balance > 50000;
"""
    },
    {
        'title': 'Joining Customers to Their Accounts',
        'pgh': 'r0v0ldi73ui6',
        'code': """SELECT c.customer_name, a.account_type, a.balance
FROM customers c
INNER JOIN accounts a ON c.customer_id = a.customer_id
ORDER BY a.balance DESC;
"""
    },
    {
        'title': 'College - STUDENT TABLE',
        'pgh': '4vw1qvm4zyca',
        'code': """SELECT DISTINCT department FROM STUDENT;
SELECT COUNT(DISTINCT department) AS total_departments FROM STUDENT;
SELECT DISTINCT department FROM STUDENT ORDER BY department ASC;
"""
    },
    {
        'title': 'Employee Performance Evaluation 1',
        'pgh': 'jazn5pl41h91',
        'code': """SELECT employee_name, performance_score FROM EMPLOYEE_PERFORMANCE WHERE performance_score > 85;
SELECT * FROM EMPLOYEE_PERFORMANCE WHERE performance_score < 30;
SELECT * FROM EMPLOYEE_PERFORMANCE WHERE performance_score > 50;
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

