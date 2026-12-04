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
        'title': 'STUDENTS ANALYSIS',
        'pgh': 'mdivs9mdz6q7',
        'code': """SELECT department, COUNT(*) AS student_count FROM STUDENTS GROUP BY department ORDER BY department ASC;
SELECT department, COUNT(*) AS student_count FROM STUDENTS GROUP BY department ORDER BY student_count DESC LIMIT 1;
"""
    },
    {
        'title': 'PLAYER_STATS',
        'pgh': 'y3rlz9iykv7s',
        'code': """SELECT game_category, COUNT(*) AS total_players, SUM(points) AS total_points FROM PLAYER_STATS GROUP BY game_category;
SELECT game_category, SUM(points) AS total_points FROM PLAYER_STATS GROUP BY game_category ORDER BY total_points DESC;
"""
    },
    {
        'title': 'Revenue',
        'pgh': 'ndsmzezz1frz',
        'code': """SELECT origin, destination, SUM(revenue) AS total_revenue, SUM(seats_sold) AS total_seats_sold
FROM Flights
GROUP BY origin, destination;
"""
    },
    {
        'title': 'Coalesce_Function',
        'pgh': 'k1jez68wfnk3',
        'code': """SELECT category,
       SUM(sales_amount) AS total_sales,
       SUM(COALESCE(discount, 0)) AS total_discount
FROM ProductSales
GROUP BY category;
"""
    },
    {
        'title': 'Common Students in Two Clubs',
        'pgh': '93asymcqb1ge',
        'code': """SELECT student_name FROM science_club
INTERSECT
SELECT student_name FROM math_club;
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

