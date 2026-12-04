import os
import requests, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"authorization": f"Bearer {TOKEN}", "content-type": "application/json"}
COURSE_ID = "b2dw0kdg00ss"

def get_pgh(asg_hash, q_hash):
    url = f"https://my.newtonschool.co/api/v1/course/h/{COURSE_ID}/assignment/h/{asg_hash}/question/h/{q_hash}/details/"
    r = requests.get(url, headers=HEADERS)
    if r.status_code == 200:
        return r.json().get("hash")
    print(f"Failed get_pgh {q_hash}: {r.status_code}")
    return None

def submit_code(pgh, code):
    url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true"
    payload = {"source_code": code, "language_id": 2004}
    r = requests.patch(url, headers=HEADERS, json=payload)
    if r.status_code != 200:
        print(f"Submit error {pgh}: {r.status_code} {r.text}")
        return False
    # Poll latest_submission
    sub_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/latest_submission/?username=sikunjyadav"
    for _ in range(12):
        time.sleep(2)
        res = requests.get(sub_url, headers=HEADERS)
        if res.status_code == 200:
            d = res.json()
            status = d.get("status")
            if status == 5:
                continue
            if status == 1:
                print(f"PASSED {pgh}!")
                return True
            else:
                print(f"FAILED {pgh}: status {status}, testcase_result: {d.get('testcase_result')}")
                return False
    return False

# List of known solutions to submit:
# Assignment uk82gbsc1tqa
subqueries = [
    ("uk82gbsc1tqa", "welwhjwwj4d8", "SELECT * FROM ACCOUNTS WHERE branch NOT IN (SELECT branch FROM ACCOUNTS WHERE balance > 75000);"),
    ("uk82gbsc1tqa", "h3ua4298x0ic", "SELECT branch, ROUND(avg_balance, 2) AS avg_balance FROM (SELECT branch, AVG(balance) AS avg_balance FROM ACCOUNTS GROUP BY branch) t WHERE avg_balance > 60000;"),
    ("uk82gbsc1tqa", "n0it5480h5yk", "SELECT * FROM ACCOUNTS WHERE balance > (SELECT AVG(balance) FROM ACCOUNTS);"),
    ("uk82gbsc1tqa", "0b38oxsq2a7f", "SELECT a.account_id, a.customer_name, a.branch, ROUND(a.balance, 2) AS balance FROM ACCOUNTS a WHERE a.balance > (SELECT AVG(b.balance) FROM ACCOUNTS b WHERE b.branch = a.branch);"),
    ("uk82gbsc1tqa", "21p5c25tutf0", "SELECT account_id, customer_name, balance FROM ACCOUNTS WHERE account_id IN (SELECT DISTINCT account_id FROM TRANSACTIONS);")
]

# Assignment f5i3digpp4o5
funcs1 = [
    ("f5i3digpp4o5", "o8dhap6wh3bj", "SELECT employeename, salary, ROUND(salary, 2) AS roundedsalary, TRUNC(salary, 2) AS truncatedsalary FROM employees;"),
    ("f5i3digpp4o5", "0an8x2k26d7e", "SELECT customer_name AS original_name, UPPER(TRIM(customer_name)) AS standardized_name FROM Customer;"),
    ("f5i3digpp4o5", "2rruz4gc8ne6", "SELECT employee_name, EXTRACT(YEAR FROM joining_date)::INT AS joining_year FROM EMPLOYEE;\nSELECT employee_name, EXTRACT(MONTH FROM joining_date)::INT AS joining_month FROM EMPLOYEE;")
]

all_tasks = subqueries + funcs1
for asg, q, code in all_tasks:
    print(f"Processing {q} in {asg}...")
    pgh = get_pgh(asg, q)
    if pgh:
        submit_code(pgh, code)
    time.sleep(1)
