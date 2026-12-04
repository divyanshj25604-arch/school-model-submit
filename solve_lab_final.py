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
        'title': 'Customer Data Cleaning_',
        'pgh': '3ryofau67c16',
        'code': """SELECT customer_id,
       UPPER(full_name) AS name_upper,
       LOWER(city) AS city_clean,
       LOWER(TRIM(email)) AS email_clean,
       LENGTH(TRIM(email)) AS email_length
FROM customers
ORDER BY email_length ASC;
"""
    },
    {
        'title': 'NULL-safe Reporting System',
        'pgh': 'dgk0zto77l8e',
        'code': """SELECT emp_name FROM employee_performance WHERE bonus IS NULL;
SELECT emp_name,
       COALESCE(bonus::TEXT, 'Not Awarded') AS bonus_display,
       COALESCE(ROUND((sales_achieved::NUMERIC / NULLIF(sales_target, 0)) * 100, 1), 0) AS achievement_pct
FROM employee_performance
WHERE sales_target IS NOT NULL
ORDER BY achievement_pct DESC;
"""
    },
    {
        'title': 'Advanced Customer Search Report',
        'pgh': '5yh86gbhzeie',
        'code': """SELECT CONCAT(UPPER(last_name), ', ', UPPER(first_name)) AS full_name,
       REPLACE(phone, ' ', '-') AS formatted_phone,
       TO_CHAR(reg_date, 'DD Month YYYY') AS joined_on,
       CONCAT(UPPER(tier), '-', UPPER(SUBSTRING(last_name FROM 1 FOR 3)), '-', cust_id) AS profile_code
FROM customer_profiles
ORDER BY tier ASC, cust_id ASC;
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

