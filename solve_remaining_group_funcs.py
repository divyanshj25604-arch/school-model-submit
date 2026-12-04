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
                print(f"Submitted {name} ({pgh}) -> result: {res.get('wrong_submission')}, status: {st}")
                return True
        except Exception as e:
            pass
    return False

solutions = [
    # 1. Region Activity Breakdown (fui51ecgb9p4)
    ("fui51ecgb9p4", "Region Activity Breakdown",
     """SELECT region, COUNT(*) AS player_count
FROM players
GROUP BY region
HAVING COUNT(*) >= 2;

SELECT region, COUNT(*) AS active_player_count
FROM players
WHERE player_status = 'Active'
GROUP BY region;"""),

    # 2. Account Tier Revenue Analysis (rtmnh2ybepgu)
    ("rtmnh2ybepgu", "Account Tier Revenue Analysis",
     """SELECT account_tier, SUM(wallet_balance) AS total_wallet_balance, AVG(wallet_balance) AS avg_wallet_balance
FROM players
GROUP BY account_tier
HAVING SUM(wallet_balance) > 150000
ORDER BY total_wallet_balance DESC;"""),

    # 3. Multi-Dimension Player Grid (2qcskyvf6wms)
    ("2qcskyvf6wms", "Multi-Dimension Player Grid",
     """SELECT region, account_tier, COUNT(*) AS player_count
FROM players
WHERE player_status = 'Active'
GROUP BY region, account_tier
HAVING COUNT(*) > 1;"""),

    # 4. GridStrike Cashback Eligibility Engine (ord01ap0yo7b)
    ("ord01ap0yo7b", "GridStrike Cashback Eligibility Engine",
     """SELECT region, SUM(wallet_balance) AS total_active_balance,
       CASE WHEN SUM(wallet_balance) > 100000 THEN 'Eligible' ELSE 'Not Eligible' END AS eligibility_status
FROM players
WHERE player_status = 'Active'
GROUP BY region;

SELECT region, SUM(wallet_balance) AS total_active_balance,
       'Eligible' AS eligibility_status
FROM players
WHERE player_status = 'Active'
GROUP BY region
HAVING SUM(wallet_balance) > 100000;"""),

    # 5. Loyalty Points Growth Calculator (0g1annys6490)
    ("0g1annys6490", "Loyalty Points Growth Calculator",
     """SELECT member_name, ROUND(base_points * POWER(1 + growth_rate, 3)) AS projected_points
FROM members;

SELECT member_name,
       ROUND(base_points * POWER(1 + growth_rate, 3)) AS projected_points,
       ABS(ROUND(base_points * POWER(1 + growth_rate, 3)) - target_pts) AS variance
FROM members
ORDER BY variance DESC;"""),

    # 6. Employee Directory Generator (2s5ks82lozku)
    ("2s5ks82lozku", "Employee Directory Generator",
     """SELECT CONCAT(last_name, ', ', first_name) AS display_name,
       CONCAT(UPPER(SUBSTRING(last_name FROM 1 FOR 3)), emp_id) AS emp_code,
       department
FROM employees
ORDER BY last_name ASC;"""),

    # 7. Subscription Expiry Management (wc5gi9opzglf)
    ("wc5gi9opzglf", "Subscription Expiry Management",
     """SELECT sub_id, plan_name, end_date,
       CONCAT('Renew by ', TO_CHAR(end_date, 'DD Mon YYYY')) AS renewal_label
FROM subscriptions
WHERE DATE_TRUNC('month', end_date) = DATE_TRUNC('month', DATE '2026-06-15');""")
]

for pgh, name, code in solutions:
    print(f"Submitting: {name} ({pgh})...")
    submit_and_wait(pgh, code, name)
    time.sleep(1)

