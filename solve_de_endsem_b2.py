import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/json'}

SOLS = [
    ("gkfomaabo6fk", 2004, "Employee data quality report", """WITH clean AS (
  SELECT emp_id, dept_id, salary, email, LOWER(TRIM(email)) AS c_email
  FROM employees
),
dup_cnt AS (
  SELECT c_email
  FROM clean
  WHERE c_email IS NOT NULL
  GROUP BY c_email
  HAVING COUNT(*) > 1
)
SELECT 'duplicate_email' AS check_name,
       (SELECT COUNT(*) FROM clean c JOIN dup_cnt d ON c.c_email = d.c_email) AS failing_rows,
       CASE WHEN (SELECT COUNT(*) FROM clean c JOIN dup_cnt d ON c.c_email = d.c_email) = 0 THEN 'PASS' ELSE 'FAIL' END AS result
UNION ALL
SELECT 'missing_department',
       COUNT(*) FILTER (WHERE dept_id IS NULL),
       CASE WHEN COUNT(*) FILTER (WHERE dept_id IS NULL) = 0 THEN 'PASS' ELSE 'FAIL' END
FROM employees
UNION ALL
SELECT 'missing_email',
       COUNT(*) FILTER (WHERE email IS NULL),
       CASE WHEN COUNT(*) FILTER (WHERE email IS NULL) = 0 THEN 'PASS' ELSE 'FAIL' END
FROM employees
UNION ALL
SELECT 'non_positive_salary',
       COUNT(*) FILTER (WHERE salary <= 0),
       CASE WHEN COUNT(*) FILTER (WHERE salary <= 0) = 0 THEN 'PASS' ELSE 'FAIL' END
FROM employees
UNION ALL
SELECT 'untrimmed_email',
       COUNT(*) FILTER (WHERE email IS NOT NULL AND email <> TRIM(email)),
       CASE WHEN COUNT(*) FILTER (WHERE email IS NOT NULL AND email <> TRIM(email)) = 0 THEN 'PASS' ELSE 'FAIL' END
FROM employees
ORDER BY check_name ASC;"""),
    ("fnuqw94c904w", 2004, "Course averages and absentees", """SELECT c.course_name,
       COUNT(e.student_id) AS enrolled,
       COUNT(e.marks) AS appeared,
       COUNT(*) FILTER (WHERE e.marks IS NULL) AS absent,
       ROUND(AVG(e.marks), 2) AS avg_marks
FROM courses c
JOIN enrollments e ON c.course_id = e.course_id
GROUP BY c.course_id, c.course_name
ORDER BY c.course_name ASC;"""),
    ("412i2dye96qv", 2004, "Credit-weighted score", """WITH scores AS (
  SELECT s.name,
         SUM(c.credits) AS credits_taken,
         FLOOR(SUM(e.marks * c.credits) * 1.0 / SUM(c.credits))::int AS weighted_score
  FROM students s
  JOIN enrollments e ON s.student_id = e.student_id
  JOIN courses c ON e.course_id = c.course_id
  WHERE e.marks IS NOT NULL
  GROUP BY s.student_id, s.name
),
ranked AS (
  SELECT name, credits_taken, weighted_score,
         DENSE_RANK() OVER (ORDER BY weighted_score DESC) AS score_rank
  FROM scores
)
SELECT name, credits_taken, weighted_score, score_rank
FROM ranked
WHERE score_rank <= 3
ORDER BY score_rank ASC, name ASC;"""),
    ("ezt8yyd8qktl", 2004, "Retained or churned in March", """SELECT c.customer_id,
       c.name,
       CASE WHEN EXISTS (
         SELECT 1 FROM orders o2
         WHERE o2.customer_id = c.customer_id
           AND o2.order_date >= '2026-03-01' AND o2.order_date < '2026-04-01'
       ) THEN 'Retained' ELSE 'Churned' END AS march_status
FROM customers c
WHERE EXISTS (
  SELECT 1 FROM orders o1
  WHERE o1.customer_id = c.customer_id
    AND o1.order_date >= '2026-02-01' AND o1.order_date < '2026-03-01'
)
ORDER BY c.customer_id ASC;"""),
    ("iccy2vwlt5k0", 2003, "Internship tracker", """db.students.find(
  {
    batch: 2025,
    skills: { $all: ["SQL", "Python"] },
    applications: { $size: 2, $elemMatch: { stage: "Interview", score: { $gte: 70 } } }
  },
  { _id: 0, name: 1, skills: 1, "applications.company": 1 }
).sort({ name: 1 });"""),
    ("3sn0wz99bjw3", 2003, "Busiest Thriller actors", """db.movies.aggregate([
  { $match: { genres: "Thriller" } },
  { $unwind: "$cast" },
  { $group: { _id: "$cast.name", movies: { $sum: 1 } } },
  { $sort: { movies: -1, _id: 1 } }
]);"""),
    ("m51k8gv0rigl", 2003, "Catalogue size per platform", """db.movies.aggregate([
  { $unwind: "$streaming" },
  { $group: { _id: "$streaming", movies: { $sum: 1 } } },
  { $sort: { movies: -1, _id: 1 } }
]);"""),
    ("hkykr7vpw03u", 2004, "Driver ratings", """SELECT d.name,
       COUNT(r.ride_id) FILTER (WHERE r.status = 'Completed') AS completed_rides,
       COUNT(r.rating) FILTER (WHERE r.status = 'Completed') AS rated_rides,
       COUNT(r.ride_id) FILTER (WHERE r.status = 'Completed' AND r.rating IS NULL) AS unrated_rides,
       ROUND(AVG(r.rating) FILTER (WHERE r.status = 'Completed'), 2) AS avg_rating
FROM drivers d
LEFT JOIN rides r ON d.driver_id = r.driver_id
GROUP BY d.driver_id, d.name
ORDER BY avg_rating DESC NULLS LAST, d.name ASC;"""),
    ("tbqf1jr4i9pm", 2004, "Pass rate by course", """SELECT c.course_name,
       COUNT(e.marks) AS appeared,
       COUNT(*) FILTER (WHERE e.marks >= 40) AS passed,
       ROUND(100.0 * COUNT(*) FILTER (WHERE e.marks >= 40) / COUNT(e.marks), 1) AS pass_rate
FROM courses c
JOIN enrollments e ON c.course_id = e.course_id
GROUP BY c.course_id, c.course_name
ORDER BY pass_rate DESC, c.course_name ASC;"""),
    ("zy2x38l08xfk", 2004, "Win-back list", """WITH ranked_orders AS (
  SELECT customer_id, order_date, status,
         ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date DESC, order_id DESC) AS rn
  FROM orders
)
SELECT c.name,
       ro.order_date AS last_order_date,
       COALESCE(ro.status, 'No orders') AS last_status
FROM customers c
LEFT JOIN ranked_orders ro ON c.customer_id = ro.customer_id AND ro.rn = 1
WHERE ro.status IS NULL OR ro.status <> 'Delivered'
ORDER BY c.name ASC;"""),
    ("011nwd6q13yy", 2004, "Daily active users", """WITH daily AS (
  SELECT login_date,
         TO_CHAR(login_date, 'DD Mon') AS day_label,
         COUNT(DISTINCT user_id) AS dau
  FROM logins
  GROUP BY login_date
)
SELECT login_date,
       day_label,
       dau,
       LAG(dau) OVER (ORDER BY login_date) AS prev_dau,
       dau - LAG(dau) OVER (ORDER BY login_date) AS change
FROM daily
ORDER BY login_date ASC;"""),
    ("3smfgwmnbayj", 2004, "Department headcount", """CREATE VIEW dept_stats AS
SELECT dept_id,
       COUNT(*) AS headcount,
       AVG(salary) AS avg_salary,
       MAX(salary) AS max_salary
FROM employees
WHERE dept_id IS NOT NULL
GROUP BY dept_id;

SELECT d.dept_name,
       ds.headcount,
       ROUND(ds.avg_salary, 0)::int AS avg_salary,
       ds.max_salary
FROM dept_stats ds
JOIN departments d ON ds.dept_id = d.dept_id
WHERE ds.avg_salary > (SELECT AVG(salary) FROM employees)
ORDER BY ds.avg_salary DESC, d.dept_name ASC;"""),
    ("gggpwvptjkuh", 2003, "Club inventory updates", """db.club_store.updateOne({ item: "VR Headset" }, { $inc: { stock: 3 }, $set: { "supplier.city": "Gurugram" } });
db.club_store.updateMany({ category: "Accessories" }, { $addToSet: { tags: "sale" } });
db.club_store.updateOne({ item: "Gamepad" }, { $push: { restock_log: 8 } });
db.club_store.updateMany({}, { $pull: { restock_log: { $lt: 3 } } });
db.club_store.updateMany({ stock: 0 }, { $unset: { discount: "" } });
db.club_store.insertOne({ item: "Drawing Tablet", category: "Devices", price: 1500, stock: 4 });
db.club_store.find({ stock: { $gte: 4 } }, { _id: 0, item: 1, stock: 1, tags: 1, supplier: 1, restock_log: 1 }).sort({ stock: -1, item: 1 });"""),
    ("rrk534olep2c", 2003, "Cheap delivery", """db.restaurants.updateMany(
  { "delivery.available": true, "delivery.min_order": { $lt: 150 } },
  { $set: { "delivery.min_order": 150 } }
);
db.restaurants.find(
  { "delivery.available": true },
  { _id: 0, name: 1, "delivery.min_order": 1 }
).sort({ "delivery.min_order": 1, name: 1 });"""),
    ("mbz1zedp3ukz", 2003, "Customer revenue pipeline", """db.orders.aggregate([
  { $match: { status: "Delivered" } },
  { $unwind: "$items" },
  { $group: { _id: "$customer_id", revenue: { $sum: "$items.amount" }, items: { $sum: "$items.qty" } } },
  { $match: { revenue: { $gte: 10000 } } },
  { $lookup: { from: "customers", localField: "_id", foreignField: "_id", as: "cust" } },
  { $unwind: "$cust" },
  { $project: { _id: 0, name: "$cust.name", revenue: 1, items: 1 } },
  { $sort: { revenue: -1, name: 1 } }
]);"""),
    ("bw285a4102mr", 2004, "Gym streak report", """SELECT m.member_name,
       mc.month_no,
       mc.visits,
       mc.visits - LAG(mc.visits) OVER (PARTITION BY mc.member_id ORDER BY mc.month_no) AS change_vs_prev,
       SUM(mc.visits) OVER (PARTITION BY mc.member_id ORDER BY mc.month_no) AS running_visits,
       FLOOR(mc.visits * 100.0 / SUM(mc.visits) OVER (PARTITION BY mc.member_id))::int AS pct_of_total
FROM monthly_checkins mc
JOIN members m ON mc.member_id = m.member_id
WHERE mc.month_no BETWEEN 3 AND 8
ORDER BY m.member_name ASC, mc.month_no ASC;"""),
    ("5skv3k38zwm6", 2004, "Pricier than average", """WITH overall AS (
  SELECT AVG(fare * 1.0 / distance_km) AS overall_avg
  FROM rides
  WHERE status = 'Completed'
),
drv AS (
  SELECT d.name,
         AVG(r.fare * 1.0 / r.distance_km) AS avg_fpk
  FROM drivers d
  JOIN rides r ON d.driver_id = r.driver_id
  WHERE r.status = 'Completed'
  GROUP BY d.driver_id, d.name
)
SELECT drv.name, ROUND(drv.avg_fpk, 2) AS avg_fare_per_km
FROM drv, overall
WHERE drv.avg_fpk > overall.overall_avg
ORDER BY avg_fare_per_km DESC, drv.name ASC;"""),
    ("wgsqj61opr02", 2004, "Duplicate emails", """WITH clean AS (
  SELECT emp_id, name, LOWER(TRIM(email)) AS c_email
  FROM employees
  WHERE email IS NOT NULL
),
counts AS (
  SELECT c_email, COUNT(*) AS shared_by
  FROM clean
  GROUP BY c_email
  HAVING COUNT(*) > 1
)
SELECT c.emp_id,
       c.name,
       LEFT(c.c_email, 1) || '***@' || SPLIT_PART(c.c_email, '@', 2) AS masked_email,
       ct.shared_by
FROM clean c
JOIN counts ct ON c.c_email = ct.c_email
ORDER BY c.c_email ASC, c.emp_id ASC;"""),
    ("mc2b4nnqswdq", 2004, "Each customer's first order", """WITH first_ord AS (
  SELECT o.customer_id, o.order_id, o.order_date,
         ROW_NUMBER() OVER (PARTITION BY o.customer_id ORDER BY o.order_date ASC, o.order_id ASC) AS rn
  FROM orders o
),
ord_val AS (
  SELECT order_id, SUM(qty * unit_price) AS val
  FROM order_items
  GROUP BY order_id
)
SELECT c.name,
       c.signup_date,
       f.order_date AS first_order_date,
       TO_CHAR(f.order_date, 'Mon YYYY') AS first_order_month,
       ov.val AS first_order_value
FROM customers c
JOIN first_ord f ON c.customer_id = f.customer_id AND f.rn = 1
JOIN ord_val ov ON f.order_id = ov.order_id
ORDER BY f.order_date ASC, c.name ASC;"""),
    ("wf2mmjttm01g", 2004, "Each driver's best day", """WITH daily AS (
  SELECT d.name, r.ride_date, SUM(r.fare) AS day_earnings
  FROM drivers d
  JOIN rides r ON d.driver_id = r.driver_id
  WHERE r.status = 'Completed'
  GROUP BY d.driver_id, d.name, r.ride_date
),
ranked AS (
  SELECT name, ride_date, day_earnings,
         RANK() OVER (PARTITION BY name ORDER BY day_earnings DESC) AS rnk
  FROM daily
)
SELECT name, ride_date, day_earnings
FROM ranked
WHERE rnk = 1
ORDER BY name ASC, ride_date ASC;"""),
    ("c3dphc7k0zhe", 2003, "Critics' picks", """db.movies.find(
  { status: "released", $or: [{ rating: { $gte: 8 } }, { "awards.wins": { $gte: 4 } }] },
  { _id: 0, title: 1, rating: 1, "awards.wins": 1 }
).sort({ "awards.wins": -1, title: 1 });"""),
    ("o5mhrpnrqs6p", 2003, "Hindi dramas", """db.movies.find(
  { languages: "Hindi", genres: "Drama" },
  { _id: 0, title: 1, genres: 1, languages: 1 }
).sort({ year: 1, title: 1 });"""),
    ("v61lscpz9vvk", 2003, "Languages on offer", """db.movies.aggregate([
  { $match: { status: "released" } },
  { $unwind: "$languages" },
  { $group: { _id: "$languages", movies: { $sum: 1 } } },
  { $sort: { movies: -1, _id: 1 } }
]);"""),
    ("ejmg7qp87t8z", 2004, "Hostel complaint board", """SELECT hb.block_name,
       COUNT(DISTINCT r.room_id) AS total_rooms,
       COUNT(c.complaint_id) FILTER (WHERE EXTRACT(YEAR FROM c.raised_on) = 2026) AS complaints_2026,
       COUNT(c.complaint_id) FILTER (WHERE EXTRACT(YEAR FROM c.raised_on) = 2026 AND c.status = 'Open') AS open_2026,
       CASE
         WHEN COUNT(c.complaint_id) FILTER (WHERE EXTRACT(YEAR FROM c.raised_on) = 2026 AND c.status = 'Open') >= 2 THEN 'Critical'
         WHEN COUNT(c.complaint_id) FILTER (WHERE EXTRACT(YEAR FROM c.raised_on) = 2026 AND c.status = 'Open') = 1 THEN 'Watch'
         ELSE 'Clear'
       END AS board_status
FROM hostel_blocks hb
JOIN rooms r ON hb.block_id = r.block_id
LEFT JOIN complaints c ON r.room_id = c.room_id
GROUP BY hb.block_id, hb.block_name
HAVING COUNT(DISTINCT r.room_id) >= 2
ORDER BY open_2026 DESC, complaints_2026 DESC, hb.block_name ASC;"""),
    ("8zxq44bjz2l4", 2004, "Remove duplicate employee records", """DELETE FROM employees e
WHERE e.email IS NOT NULL
  AND e.emp_id > (
    SELECT MIN(e2.emp_id)
    FROM employees e2
    WHERE e2.email IS NOT NULL
      AND LOWER(TRIM(e2.email)) = LOWER(TRIM(e.email))
  );
SELECT emp_id, name, email
FROM employees
WHERE dept_id = 2
ORDER BY emp_id ASC;"""),
    ("utib8vkt43xm", 2004, "First login and week one", """SELECT u.username,
       MIN(l.login_date) AS first_login,
       COUNT(DISTINCT CASE WHEN l.login_date BETWEEN u.joined_on AND u.joined_on + INTERVAL '6 days' THEN l.login_date END) AS active_days_week1
FROM users u
LEFT JOIN logins l ON u.user_id = l.user_id
GROUP BY u.user_id, u.username
ORDER BY u.username ASC;"""),
    ("c7w3yxvigmkx", 2004, "Headcount growth by year", """WITH yr AS (
  SELECT EXTRACT(YEAR FROM hire_date)::int AS hire_year, COUNT(*) AS hires
  FROM employees
  GROUP BY 1
)
SELECT hire_year,
       hires,
       SUM(hires) OVER (ORDER BY hire_year) AS total_headcount
FROM yr
ORDER BY hire_year ASC;"""),
    ("2fh0lu1gecnb", 2004, "Comebacks after a break", """WITH days AS (
  SELECT DISTINCT user_id, login_date
  FROM logins
),
lags AS (
  SELECT user_id, login_date AS came_back_on,
         LAG(login_date) OVER (PARTITION BY user_id ORDER BY login_date) AS previous_login
  FROM days
)
SELECT u.username, l.previous_login, l.came_back_on
FROM lags l
JOIN users u ON l.user_id = u.user_id
WHERE l.previous_login IS NOT NULL
  AND l.came_back_on - l.previous_login >= 3
ORDER BY u.username ASC, l.came_back_on ASC;"""),
    ("11wd64knuftm", 2003, "Meena Rao in a lead role", """db.movies.find(
  { cast: { $elemMatch: { name: "Meena Rao", role: "Lead" } } },
  { _id: 0, title: 1, year: 1 }
).sort({ year: 1 });"""),
    ("m5bt1t8cbeed", 2003, "Mumbai price hike", """db.restaurants.updateMany({ city: "Mumbai" }, { $inc: { cost_for_two: 100 } });
db.restaurants.aggregate([
  { $group: { _id: "$city", avg_cost: { $avg: "$cost_for_two" } } },
  { $project: { _id: 1, avg_cost: { $round: ["$avg_cost", 0] } } },
  { $sort: { avg_cost: -1, _id: 1 } }
]);""")
]

for pgh, lang_id, title, code in SOLS:
    url = f'https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true'
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, headers=HEADERS, data=json.dumps({'source_code': code, 'language_id': lang_id}).encode(), method='PATCH')
            with urllib.request.urlopen(req) as resp:
                print('Submitted:', title)
                break
        except Exception as e:
            if '429' in str(e):
                time.sleep(3)
            else:
                print('ERR', title, e)
                break
    time.sleep(1.0)

time.sleep(5)
passed = 0
for pgh, _, title, _ in SOLS:
    with urllib.request.urlopen(urllib.request.Request(f'https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/', headers=HEADERS)) as resp:
        m = json.load(resp).get('assignment_course_user_question_mapping', {})
        pts, mx = m.get('points', 0), m.get('max_achievable_points', 0)
        if pts and mx and pts >= mx:
            passed += 1
        else:
            print(f'CHECK {title} ({pgh}): {pts}/{mx}')
print(f'BATCH 2 SUMMARY: {passed}/{len(SOLS)} passed')
