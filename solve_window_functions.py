import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}

def submit_and_wait(pgh, code, name):
    url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true"
    payload = json.dumps({"source_code": code, "language_id": 2004}).encode()
    req = urllib.request.Request(url, headers=HEADERS, data=payload, method="PATCH")
    try:
        with urllib.request.urlopen(req) as resp:
            pass
    except Exception as e:
        print(f"Error submitting {name} ({pgh}): {e}")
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
                print(f"Submitted {name} ({pgh}) -> result: {res.get('wrong_submission')}, status: {st}, tc: {res.get('submission_test_case_mappings')}")
                return True
        except Exception as e:
            pass
    return False

solutions = [
    # 1. Account Balance Ranking System
    ("trypbb3xzv2d", "Account Balance Ranking System",
     """SELECT account_holder, branch, balance,
       ROW_NUMBER() OVER (ORDER BY balance DESC) AS row_num,
       RANK() OVER (ORDER BY balance DESC) AS rnk,
       DENSE_RANK() OVER (ORDER BY balance DESC) AS dense_rnk
FROM accounts
ORDER BY balance DESC;"""),

    # 2. Top-3 Accounts per Branch
    ("j8vxqmn6isk4", "Top-3 Accounts per Branch",
     """SELECT account_holder, branch, balance, rn
FROM (
    SELECT account_holder, branch, balance,
           DENSE_RANK() OVER (PARTITION BY branch ORDER BY balance DESC) AS rn
    FROM accounts
) sub
WHERE rn <= 3
ORDER BY branch ASC, balance DESC;"""),

    # 3. Newton Bank: Window vs GROUP BY Contrast
    ("612zpg8nczeb", "Newton Bank: Window vs GROUP BY Contrast",
     """SELECT account_holder, branch, balance,
       SUM(balance) OVER (PARTITION BY branch) AS branch_total
FROM accounts
ORDER BY branch ASC, balance DESC;"""),

    # 4. Balance Quartile Assignment
    ("mwn6tidel3r3", "Balance Quartile Assignment",
     """SELECT account_holder, branch, balance,
       NTILE(4) OVER (ORDER BY balance DESC) AS tile_all,
       NTILE(4) OVER (PARTITION BY branch ORDER BY balance DESC) AS tile_by_branch
FROM accounts
ORDER BY balance DESC;"""),

    # 5. Branch-Level Balance Ranking
    ("5a48b7gzaffz", "Branch-Level Balance Ranking",
     """SELECT account_holder, branch, balance,
       RANK() OVER (PARTITION BY branch ORDER BY balance DESC) AS branch_rank,
       DENSE_RANK() OVER (PARTITION BY branch ORDER BY balance DESC) AS branch_dense_rank
FROM accounts
ORDER BY branch ASC, balance DESC;"""),

    # 6. Cumulative Balance Running Total
    ("qbpytr313ali", "Cumulative Balance Running Total",
     """SELECT account_holder, opened_date, balance,
       SUM(balance) OVER (ORDER BY opened_date ASC ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_total
FROM accounts
ORDER BY opened_date ASC;"""),

    # 7. Month-on-Month Balance Trend
    ("pp8i7r036j2b", "Month-on-Month Balance Trend",
     """SELECT account_holder, opened_date, balance,
       COALESCE(LAG(balance) OVER (ORDER BY opened_date ASC), 0) AS prev_balance,
       LEAD(balance) OVER (ORDER BY opened_date ASC) AS next_balance,
       balance - COALESCE(LAG(balance) OVER (ORDER BY opened_date ASC), 0) AS balance_change
FROM accounts
ORDER BY opened_date ASC;"""),

    # 8. Newton Bank Duplicate Account Cleanup
    ("ei7ha862ahnl", "Newton Bank Duplicate Account Cleanup",
     """DELETE FROM accounts
WHERE account_id NOT IN (
    SELECT MIN(account_id)
    FROM accounts
    GROUP BY account_holder, branch
);
SELECT account_id, account_holder, branch, balance
FROM accounts
ORDER BY account_holder ASC, branch ASC;""")
]

for pgh, name, code in solutions:
    print(f"Submitting: {name} ({pgh})...")
    submit_and_wait(pgh, code, name)
    time.sleep(1)

