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
        'title': 'Customer Name Pattern Matching',
        'pgh': 'sito3gi27guo',
        'lang': 2004,
        'code': """SELECT customer_name FROM customers WHERE customer_name LIKE 'A____';
"""
    },
    {
        'title': 'Electronics Inventory Audit',
        'pgh': '5pfgjzw4bxst',
        'lang': 2004,
        'code': """SELECT product_name, category FROM products WHERE category = 'Electronics';
"""
    },
    {
        'title': 'Swiggy Restaurant Locator',
        'pgh': 'licvtwyolmew',
        'lang': 2004,
        'code': """SELECT restaurant_name, cuisine FROM restaurants WHERE cuisine IN ('North Indian', 'Chinese', 'Italian');
"""
    },
    {
        'title': 'Scholarship Eligibility Checker',
        'pgh': 'st5q4w8hn20h',
        'lang': 2004,
        'code': """SELECT student_name, department, score FROM students WHERE score >= 80 AND department IN ('Computer Science', 'Information Technology') AND (is_suspended = FALSE OR is_suspended IS NULL);
"""
    },
    {
        'title': 'Mongo Optional',
        'pgh': 'cy6138nj272w',
        'lang': 2003,
        'code': """db.courses.aggregate([
  { $match: { course_name: "MongoDB" } },
  {
    $lookup: {
      from: "scores",
      localField: "course_id",
      foreignField: "course_id",
      as: "score_docs"
    }
  },
  { $unwind: "$score_docs" },
  {
    $lookup: {
      from: "students",
      localField: "score_docs.student_id",
      foreignField: "student_id",
      as: "student_docs"
    }
  },
  { $unwind: "$student_docs" },
  {
    $group: {
      _id: "$student_docs.name"
    }
  }
]);
"""
    }
]

def submit(pgh, code, lang, title):
    url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true"
    payload = {
        "hash": pgh,
        "standard_input": None,
        "source_code": code,
        "language_id": lang,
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
    submit(t['pgh'], t['code'], t['lang'], t['title'])
    time.sleep(1)

