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
        'title': 'Book_store',
        'pgh': 'sagakpg4fa0p',
        'code': """CREATE TABLE BOOK_STORE (
    book_id INT,
    book_title VARCHAR(100),
    price DECIMAL(7,2)
);

ALTER TABLE BOOK_STORE ADD COLUMN stock_quantity INT;
ALTER TABLE BOOK_STORE ALTER COLUMN book_title TYPE VARCHAR(200);

INSERT INTO BOOK_STORE (book_id, book_title, price, stock_quantity) VALUES
(201, 'The Alchemist', 499.00, 20),
(202, 'Atomic Habits', 799.00, 15),
(203, 'Rich Dad Poor Dad', 650.00, 10),
(204, 'Ikigai', 550.00, 18),
(205, 'Deep Work', 720.00, 12);

SELECT * FROM BOOK_STORE;
"""
    },
    {
        'title': 'Student_results',
        'pgh': '4xx3q970lzyz',
        'code': """UPDATE STUDENT_RESULTS SET marks = 85 WHERE student_id = 103;
DELETE FROM STUDENT_RESULTS WHERE marks < 35;
SELECT * FROM STUDENT_RESULTS;
"""
    },
    {
        'title': 'Define and populate a courses table',
        'pgh': 'stovdsa0ijg7',
        'code': """CREATE TABLE courses (
    course_id INTEGER PRIMARY KEY,
    course_name TEXT,
    credits INTEGER
);

INSERT INTO courses (course_id, course_name, credits) VALUES
(1, 'Databases', 4),
(2, 'Operating Systems', 3),
(3, 'Algorithms', 4);

SELECT * FROM courses;
"""
    },
    {
        'title': 'Add a status column',
        'pgh': '1v3ui051m5hx',
        'code': """ALTER TABLE employees ADD COLUMN status TEXT DEFAULT 'active';
SELECT emp_id, emp_name, status FROM employees;
"""
    },
    {
        'title': 'Configure report-table permissions',
        'pgh': '0nfh73lrrpz0',
        'code': """GRANT SELECT ON reports TO PUBLIC;
REVOKE INSERT ON reports FROM PUBLIC;
SELECT grantee, privilege_type
FROM information_schema.role_table_grants
WHERE table_name = 'reports' AND grantee = 'PUBLIC';
"""
    },
    {
        'title': 'Department bonus',
        'pgh': 'm05bxf4nsk8h',
        'code': """UPDATE employees SET salary = salary + 5000 WHERE department = 'Sales';
SELECT emp_id, emp_name, department, salary FROM employees;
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

