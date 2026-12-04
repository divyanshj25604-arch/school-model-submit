import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {
    'Authorization': f'Bearer {TOKEN}',
    'Content-Type': 'application/json',
    'User-Agent': 'Mozilla/5.0'
}

pgh = 'efb6q74yhs9u'
code = """CREATE TABLE MY_PRODUCTS (
    product_id INT PRIMARY KEY,
    product_name VARCHAR(50),
    price DECIMAL(8,2),
    stock INT
);

INSERT INTO MY_PRODUCTS (product_id, product_name, price, stock) VALUES
(101, 'Laptop', 55000.00, 10),
(102, 'Mouse', 799.00, 50),
(103, 'Keyboard', 1499.00, 30),
(104, 'Monitor', 12000.00, 15),
(105, 'Printer', 8500.00, 8);

SELECT * FROM MY_PRODUCTS;
"""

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
with urllib.request.urlopen(req, timeout=15) as resp:
    print("PATCH status:", resp.status)

for _ in range(8):
    time.sleep(2)
    sub_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/latest_submission/?username=sikunjyadav"
    req_s = urllib.request.Request(sub_url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req_s, timeout=10) as resp:
            d = json.load(resp)
            st = d.get("current_status")
            print("Status:", st, "passed:", d.get("number_of_test_cases_passing"), "/", d.get("total_test_cases"))
            if st == 3:
                print("ACCEPTED!")
                break
            elif st is not None and st > 3:
                print("FAILED:", d.get("compile_error"), d.get("runtime_error"))
                break
    except Exception as e:
        print("Polling error:", e)
