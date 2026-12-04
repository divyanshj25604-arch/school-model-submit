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
        'title': 'Extract Email Domain',
        'pgh': '1oxubagqbzf0',
        'code': """SELECT username,
       LOWER(SUBSTRING(email FROM '@([a-zA-Z0-9-]+\\.[a-zA-Z0-9-.]+)$')) AS email_domain
FROM users
ORDER BY user_id;
"""
    },
    {
        'title': 'Recent Orders',
        'pgh': 'n4jfc45rkvq2',
        'code': """SELECT order_id, customer_name, order_date
FROM orders
WHERE order_date >= DATE '2025-07-20' - INTERVAL '30 days'
  AND order_date <= DATE '2025-07-20'
ORDER BY order_date DESC;
"""
    },
    {
        'title': 'Orders Placed This Month',
        'pgh': '2j7qnp1gmsdc',
        'code': """SELECT order_id, customer_name, order_date
FROM orders
WHERE order_date >= '2025-07-01' AND order_date <= '2025-07-31'
ORDER BY order_date ASC;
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

