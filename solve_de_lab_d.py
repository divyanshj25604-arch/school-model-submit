import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}
CID = "03tas891y9kp"

with open("all_known_solutions.json") as f:
    all_sols = json.load(f)

with open(f"unsolved_{CID}.json") as f:
    unsolved = json.load(f)

# Custom overrides
custom_sols = {
    "Total revenue for category": (2003, """db.sales.aggregate([
  {
    $group: {
      _id: "$category",
      totalRevenue: {
        $sum: { $multiply: ["$quantity", "$price"] }
      }
    }
  },
  {
    $project: {
      _id: 0,
      category: "$_id",
      totalRevenue: 1
    }
  },
  {
    $sort: {
      category: 1
    }
  }
]);"""),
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

def get_pgh(asg_h, qh):
    url = f"https://my.newtonschool.co/api/v1/course/h/{CID}/assignment/h/{asg_h}/question/h/{qh}/details/"
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
        d = json.load(resp)
        return d.get("hash")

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

    sub_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/latest_submission/?username=anshsinghofficial2005"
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

print(f"Starting submission for {len(unsolved)} questions in DE Lab 2 - D...")
for u in unsolved:
    title = u['q_title'].strip()
    asg_h = u['asg_hash']
    qh = u['q_hash']

    if title in custom_sols:
        lid, code = custom_sols[title]
    elif title in all_sols:
        code = all_sols[title]
        lid = 2003
    else:
        print(f"No solution for {title}")
        continue

    pgh = get_pgh(asg_h, qh)
    if not pgh:
        print(f"No pgh for {title}")
        continue

    print(f"\nSubmitting: {title} ({pgh}, lang: {lid})...")
    submit_item(pgh, code, lid, title)
    time.sleep(1)

