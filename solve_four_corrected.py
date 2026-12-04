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
        'title': 'Multi-Condition Search Dashboard',
        'pgh': 'wqe6i47ne1rz',
        'code': """SELECT * FROM patients WHERE department IN ('Cardiology', 'Neurology') AND status IN ('Admitted', 'Critical');
SELECT * FROM patients WHERE diagnosis LIKE '%Artery%' OR diagnosis LIKE '%Bronchitis%';
SELECT * FROM patients WHERE gender = 'Female' AND age > 30 AND insurance IN ('StarHealth', 'MaxBupa') ORDER BY age DESC;
"""
    },
    {
        'title': 'Amazon-Style Product Listing System',
        'pgh': 'juvlx6tu1wj2',
        'code': """SELECT * FROM products ORDER BY price ASC;
SELECT * FROM products ORDER BY rating DESC, reviews_count DESC LIMIT 2;
SELECT * FROM products ORDER BY product_id ASC LIMIT 5 OFFSET 0;
SELECT * FROM products ORDER BY product_id ASC LIMIT 5 OFFSET 5;
SELECT * FROM products ORDER BY product_id ASC LIMIT 5 OFFSET 10;
SELECT * FROM products WHERE in_stock = TRUE ORDER BY price ASC LIMIT 3;
"""
    },
    {
        'title': 'Full Retrieval Workflow System',
        'pgh': '33q10x2xe5jp',
        'code': """SELECT title, author, rating FROM books WHERE rating >= 4.7 ORDER BY rating DESC;
SELECT * FROM books WHERE publication_year BETWEEN 2010 AND 2020 AND available_copies > 1;
SELECT DISTINCT genre FROM books;
SELECT * FROM books WHERE author LIKE '% M%';
"""
    },
    {
        'title': 'Extract Email Domain',
        'pgh': '1oxubagqbzf0',
        'code': """SELECT username,
       LOWER(SUBSTRING(email FROM '@(?:.*\\.)?([^.]+\\.[^.]+)$')) AS email_domain
FROM users
ORDER BY user_id;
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

