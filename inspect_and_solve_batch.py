import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}
CID = "b2dw0kdg00ss"

def get_question_info(asg_h, qh):
    url = f"https://my.newtonschool.co/api/v1/course/h/{CID}/assignment/h/{asg_h}/question/h/{qh}/details/"
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req) as resp:
            d = json.load(resp)
            pgh = d.get('hash')
            pg_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/"
            with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp_pg:
                d_pg = json.load(resp_pg)
                aq = d_pg.get('assignment_question', {})
                return {
                    'pgh': pgh,
                    'title': aq.get('question_title'),
                    'description': aq.get('description'),
                    'input': aq.get('input'),
                    'output': aq.get('output'),
                    'code_template': d_pg.get('code_template')
                }
    except Exception as e:
        print(f"Error getting info for {qh}: {e}")
        return None

def submit_solution(pgh, code):
    url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true"
    payload = json.dumps({"source_code": code, "language_id": 2004}).encode()
    req = urllib.request.Request(url, headers=HEADERS, data=payload, method="PATCH")
    try:
        with urllib.request.urlopen(req) as resp:
            pass
    except Exception as e:
        print(f"Error submitting {pgh}: {e}")
        return False

    sub_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/latest_submission/?username=sikunjyadav"
    for _ in range(12):
        time.sleep(2)
        try:
            with urllib.request.urlopen(urllib.request.Request(sub_url, headers=HEADERS)) as resp:
                res = json.load(resp)
                st = res.get('status')
                if st == 5:
                    continue
                if st == 1:
                    print(f"SUCCESS {pgh}!")
                    return True
                else:
                    print(f"FAILED {pgh}: status {st}, tc: {res.get('testcase_result')}")
                    return False
        except Exception as e:
            print(f"Polling error {pgh}: {e}")
    return False

# First let's solve the 5 subquery questions in uk82gbsc1tqa
uk82_sol = {
    "c1tm7az6xqzv": "SELECT * FROM ACCOUNTS WHERE branch NOT IN (SELECT branch FROM ACCOUNTS WHERE balance > 75000);",
    "32f05k97m88v": "SELECT branch, ROUND(avg_balance, 2) AS avg_balance FROM (SELECT branch, AVG(balance) AS avg_balance FROM ACCOUNTS GROUP BY branch) t WHERE avg_balance > 60000;",
    "1fo8pyyvy62b": "SELECT * FROM ACCOUNTS WHERE balance > (SELECT AVG(balance) FROM ACCOUNTS);",
    "rvc9por5v68x": "SELECT a.account_id, a.customer_name, a.branch, ROUND(a.balance, 2) AS balance FROM ACCOUNTS a WHERE a.balance > (SELECT AVG(b.balance) FROM ACCOUNTS b WHERE b.branch = a.branch);",
    "p6v3x51do6jj": "SELECT account_id, customer_name, balance FROM ACCOUNTS WHERE account_id IN (SELECT DISTINCT account_id FROM TRANSACTIONS);"
}

print("--- Solving uk82gbsc1tqa questions ---")
for qh, code in uk82_sol.items():
    info = get_question_info("uk82gbsc1tqa", qh)
    if info:
        print(f"Submitting {info['title']} ({info['pgh']})...")
        submit_solution(info['pgh'], code)
    time.sleep(1)

# Also let's solve Employee Data Analysis Q (8hyh6gfenk0i in f5i3digpp4o5)
print("\n--- Solving 8hyh6gfenk0i ---")
info = get_question_info("f5i3digpp4o5", "8hyh6gfenk0i")
if info:
    print(info['title'], "PGH:", info['pgh'])
    print("Output:\n", info['output'])
    # check description / output
    code = "SELECT employee_name, EXTRACT(YEAR FROM joining_date)::INT AS joining_year FROM EMPLOYEE;\nSELECT employee_name, EXTRACT(MONTH FROM joining_date)::INT AS joining_month FROM EMPLOYEE;"
    submit_solution(info['pgh'], code)

