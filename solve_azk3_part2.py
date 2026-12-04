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
        'title': 'Product Search by Name',
        'pgh': 'n6r5w5wu7nil',
        'code': """SELECT * FROM products WHERE product_name LIKE '%Samsung%';
SELECT * FROM products WHERE product_name LIKE 'Apple%';
SELECT * FROM products WHERE product_name LIKE '%Laptop';
SELECT * FROM products WHERE category = 'Audio' AND product_name LIKE '%Headphones%';
"""
    },
    {
        'title': 'Customer Region Filtering',
        'pgh': 'ofe8w4vejacm',
        'code': """SELECT * FROM customers WHERE region IN ('Asia-Pacific', 'Middle East');
SELECT * FROM customers WHERE country IN ('USA', 'Canada', 'UK') AND order_count >= 10;
SELECT * FROM customers WHERE account_type NOT IN ('Enterprise', 'Government');
SELECT * FROM customers WHERE region NOT IN ('Europe', 'North America') AND order_count > 5;
"""
    },
    {
        'title': 'Multi-Condition Search Dashboard',
        'pgh': 'wqe6i47ne1rz',
        'code': """SELECT * FROM patients WHERE department = 'Cardiology' AND city = 'Mumbai';
SELECT * FROM patients WHERE (age > 60 OR status = 'Critical') AND insurance IS NOT NULL;
SELECT * FROM patients WHERE department = 'Neurology' AND status != 'Discharged' AND NOT (city = 'Delhi' OR insurance = 'StarHealth');
"""
    },
    {
        'title': 'Username Pattern Validation',
        'pgh': 't988581s575v',
        'code': """SELECT username FROM users WHERE username LIKE 'alice%';
SELECT username FROM users WHERE username LIKE '%_001';
SELECT username FROM users WHERE username LIKE 'usr#_%' ESCAPE '#';
SELECT username FROM users WHERE username LIKE '%\%%' ESCAPE '\\';
"""
    },
    {
        'title': 'Amazon-Style Product Listing System',
        'pgh': 'juvlx6tu1wj2',
        'code': """SELECT * FROM products ORDER BY price ASC;
SELECT * FROM products ORDER BY rating DESC, price ASC;
SELECT * FROM products ORDER BY category ASC, price DESC;
SELECT * FROM products ORDER BY price ASC LIMIT 5 OFFSET 0;
SELECT * FROM products ORDER BY price ASC LIMIT 5 OFFSET 5;
SELECT * FROM products WHERE in_stock = TRUE ORDER BY rating DESC LIMIT 3;
"""
    },
    {
        'title': 'Full Retrieval Workflow System',
        'pgh': '33q10x2xe5jp',
        'code': """SELECT title, author, rating FROM books WHERE available_copies > 0 ORDER BY rating DESC LIMIT 3;
SELECT * FROM books WHERE genre = 'Self-Help' AND publication_year > 2015 ORDER BY publication_year DESC;
SELECT DISTINCT genre FROM books ORDER BY genre ASC;
SELECT * FROM books WHERE available_copies = 1 ORDER BY title ASC LIMIT 1;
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

