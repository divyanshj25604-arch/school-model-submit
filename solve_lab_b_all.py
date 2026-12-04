import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}

with open("lab_b_detailed_unsolved.json") as f:
    items = json.load(f)

with open("parsed_md_solutions.json") as f:
    md_sols = json.load(f)

# Custom solutions for the 2 SQL questions
custom_sols = {
    "Common Students in Two Clubs": (2004, """SELECT student_name FROM science_club
INTERSECT
SELECT student_name FROM math_club;"""),
    
    "Multi-Clause: Scalar SELECT and Correlated WHERE": (2004, """SELECT a.account_holder, a.branch,
       ROUND(a.balance, 2) AS balance,
       ROUND((SELECT AVG(b.balance) FROM accounts b WHERE b.branch = a.branch), 2) AS branch_avg,
       ROUND(a.balance - (SELECT AVG(b.balance) FROM accounts b WHERE b.branch = a.branch), 2) AS balance_diff,
       CASE
           WHEN (a.balance - (SELECT AVG(b.balance) FROM accounts b WHERE b.branch = a.branch)) > 100000 THEN 'Significantly Above'
           ELSE 'Moderately Above'
       END AS performance_label
FROM accounts a
WHERE a.balance > (SELECT AVG(c.balance) FROM accounts c WHERE c.branch = a.branch)
ORDER BY balance_diff DESC;""")
}

def submit_item(pgh, code, lid, title):
    url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true"
    payload = json.dumps({"source_code": code, "language_id": lid}).encode()
    req = urllib.request.Request(url, headers=HEADERS, data=payload, method="PATCH")
    try:
        with urllib.request.urlopen(req) as resp:
            pass
    except Exception as e:
        print(f"Submit error {title} ({pgh}): {e}")
        return False

    sub_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/latest_submission/?username=yrb1907"
    for _ in range(8):
        time.sleep(2)
        try:
            with urllib.request.urlopen(urllib.request.Request(sub_url, headers=HEADERS)) as resp:
                res = json.load(resp)
                mappings = res.get("submission_test_case_mappings", [])
                if mappings:
                    st = mappings[0].get("status")
                    if st not in [2, 5]:
                        st_text = mappings[0].get("status_text")
                        print(f"[{title}] -> {st_text} (status {st}, wrong: {res.get('wrong_submission')})")
                        return st == 3
        except Exception as e:
            pass
    return False

# Iterate and submit
for item in items:
    title = item['title']
    pgh = item['pgh']
    
    if title in custom_sols:
        lid, code = custom_sols[title]
    elif title in md_sols:
        code = md_sols[title]
        # In Total revenue for category we noticed it needed db.sales.aggregate rather than db.products.aggregate if mentioned
        if title == "Total revenue for category":
            code = code.replace("db.products.aggregate", "db.sales.aggregate")
        lid = 2003
    else:
        print(f"Skipping {title} (no solution)")
        continue

    print(f"\nSubmitting: {title} ({pgh}, lang: {lid})...")
    submit_item(pgh, code, lid, title)
    time.sleep(1)

