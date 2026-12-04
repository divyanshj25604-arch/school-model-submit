import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/json'}

SOLS = [
    ("o1syh452rck7", 2003, "customerRecord", """db.customerRecord.aggregate([
  { $group: { _id: "$customer_id", totalPurchases: { $sum: 1 }, totalSpent: { $sum: "$amount" }, avgPurchaseAmount: { $avg: "$amount" } } },
  { $project: { _id: 1, totalPurchases: 1, totalSpent: 1, avgPurchaseAmount: { $round: ["$avgPurchaseAmount", 2] } } },
  { $sort: { totalSpent: -1 } }
]);"""),
    ("uirbs14btx1f", 2004, "Logins per user", """SELECT u.username, COUNT(l.user_id) AS total_logins
FROM users u
LEFT JOIN logins l ON u.user_id = l.user_id
GROUP BY u.user_id, u.username
ORDER BY total_logins DESC, u.username ASC;"""),
    ("gowzxtik52n8", 2004, "Active days per user", """SELECT u.username,
       COUNT(l.user_id) AS logins,
       COUNT(DISTINCT l.login_date) AS active_days
FROM users u
LEFT JOIN logins l ON u.user_id = l.user_id
GROUP BY u.user_id, u.username
ORDER BY active_days DESC, u.username ASC;"""),
    ("stw9001xftvp", 2004, "Tips and clean-up in rides", """ALTER TABLE rides ADD COLUMN tip INT NOT NULL DEFAULT 0;
INSERT INTO rides (ride_id, driver_id, rider_id, ride_date, city, distance_km, fare, status)
VALUES (16, 5, 17, '2026-10-10', 'Pune', 6.5, 190, 'Completed');
UPDATE rides SET tip = 20 WHERE rating = 5;
DELETE FROM rides WHERE status = 'Cancelled';
SELECT ride_id, driver_id, city, fare, status, rating, tip
FROM rides
WHERE ride_id >= 12
ORDER BY ride_id ASC;"""),
    ("bujwbsmlzdwd", 2004, "Clean the email list", """SELECT emp_id,
       COALESCE(LOWER(TRIM(email)), 'missing') AS clean_email,
       COALESCE(SPLIT_PART(LOWER(TRIM(email)), '@', 1), 'missing') AS username
FROM employees
ORDER BY emp_id ASC;"""),
    ("7uzljrk489mt", 2003, "Fest event picker", """db.events.find(
  {
    type: { $in: ["Workshop", "Talk"] },
    $and: [
      { $or: [{ fee: 0 }, { rating: { $gte: 4.5 } }] },
      { $or: [{ seats_left: { $gt: 10 } }, { venue: "Main Auditorium" }] }
    ],
    status: { $ne: "cancelled" },
    registration_link: { $exists: true, $ne: null }
  },
  { _id: 0, title: 1, club: 1, fee: 1, rating: 1, seats_left: 1 }
).sort({ rating: -1, title: 1 }).limit(4);"""),
    ("t56n2xq7qc7q", 2003, "Netflix standouts", """db.movies.find(
  {
    streaming: "Netflix",
    $or: [{ rating: { $gte: 8 } }, { "awards.wins": { $gte: 2 } }]
  },
  { _id: 0, title: 1, rating: 1, "awards.wins": 1 }
).sort({ title: 1 });"""),
    ("o04kj706dn3j", 2003, "Order status counts", """db.orders.aggregate([
  { $group: { _id: "$status", orders: { $sum: 1 } } },
  { $sort: { orders: -1, _id: 1 } }
]);"""),
    ("kn3yvwrmtanx", 2004, "Canteen regulars", """SELECT student_id,
       COUNT(*) AS total_orders,
       SUM(amount) AS total_spent,
       SUM(CASE WHEN payment_mode = 'UPI' THEN 1 ELSE 0 END) AS upi_orders,
       ROUND(AVG(amount), 2) AS avg_order
FROM canteen_orders
WHERE order_date BETWEEN '2026-10-01' AND '2026-10-31'
  AND (status IS NULL OR status <> 'Refunded')
GROUP BY student_id
HAVING COUNT(*) >= 3
ORDER BY total_spent DESC, student_id ASC;"""),
    ("3l2x71jfvmru", 2004, "Tenure buckets", """WITH t AS (
  SELECT CASE
           WHEN EXTRACT(YEAR FROM AGE('2026-12-01'::date, hire_date)) < 3 THEN '0-2 yrs'
           WHEN EXTRACT(YEAR FROM AGE('2026-12-01'::date, hire_date)) <= 5 THEN '3-5 yrs'
           ELSE '6+ yrs'
         END AS tenure_bucket
  FROM employees
)
SELECT tenure_bucket, COUNT(*) AS employees
FROM t
GROUP BY tenure_bucket
ORDER BY employees DESC, tenure_bucket ASC;"""),
    ("krjtcgtbzraq", 2004, "Discounted sales", """SELECT oi.order_id,
       p.product_name,
       p.price,
       oi.unit_price,
       FLOOR((p.price - oi.unit_price) * 100.0 / p.price)::int AS discount_pct
FROM order_items oi
JOIN products p ON oi.product_id = p.product_id
WHERE oi.unit_price < p.price
ORDER BY discount_pct DESC, oi.order_id ASC;"""),
    ("21yv0yir85yd", 2004, "Grade distribution", """SELECT UPPER(LEFT(c.course_name, 3)) AS course_code,
       COUNT(*) FILTER (WHERE e.marks >= 85) AS a_count,
       COUNT(*) FILTER (WHERE e.marks < 40) AS f_count,
       COUNT(*) FILTER (WHERE e.marks IS NULL) AS absent
FROM courses c
LEFT JOIN enrollments e ON c.course_id = e.course_id
GROUP BY c.course_id, c.course_name
ORDER BY course_code ASC;"""),
    ("3anjdytnq7yi", 2004, "Mid-level hires", """SELECT name, dept_id, salary, EXTRACT(YEAR FROM hire_date)::int AS hire_year
FROM employees
WHERE dept_id IN (1, 2)
  AND hire_date >= '2021-01-01'
  AND salary BETWEEN 100000 AND 160000
ORDER BY salary DESC, name ASC;"""),
    ("k327xtklu89g", 2003, "Mark an order delivered", """db.orders.updateOne(
  { order_no: "ORD-311" },
  { $set: { status: "Delivered", "payment.paid": true } }
);
db.orders.find(
  { order_no: "ORD-311" },
  { _id: 0, order_no: 1, status: 1, payment: 1 }
).sort({ order_no: 1 });"""),
    ("bntblknaslmx", 2003, "Recent hits", """db.movies.updateMany(
  { year: { $gt: 2020 }, rating: { $gte: 7.5 } },
  { $set: { badge: "hit" } }
);
db.movies.find(
  { badge: "hit" },
  { _id: 0, title: 1, year: 1, rating: 1, badge: 1 }
).sort({ rating: -1, title: 1 });"""),
    ("bngmy81cqx5i", 2003, "Released Hindi movies", """db.movies.find(
  { status: "released", languages: "Hindi", runtime: { $gt: 120 } },
  { _id: 0, title: 1, runtime: 1 }
).sort({ runtime: -1, title: 1 });"""),
    ("t1586vdcqez5", 2004, "Average order value by city", """WITH order_totals AS (
  SELECT o.order_id, c.city, SUM(oi.qty * oi.unit_price) AS order_val
  FROM orders o
  JOIN customers c ON o.customer_id = c.customer_id
  JOIN order_items oi ON o.order_id = oi.order_id
  WHERE o.status = 'Delivered'
  GROUP BY o.order_id, c.city
)
SELECT city,
       COUNT(*) AS delivered_orders,
       ROUND(AVG(order_val), 2) AS avg_order_value
FROM order_totals
GROUP BY city
ORDER BY avg_order_value DESC, city ASC;"""),
    ("l0lth5bolq1b", 2004, "Customers with a perfect record", """SELECT c.name, COUNT(*) AS total_orders
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.customer_id, c.name
HAVING COUNT(*) = COUNT(*) FILTER (WHERE o.status = 'Delivered')
ORDER BY total_orders DESC, c.name ASC;"""),
    ("9zoo4xb0ip6k", 2004, "Beating the class average", """WITH avg_tbl AS (
  SELECT course_id, AVG(marks) AS avg_marks
  FROM enrollments
  GROUP BY course_id
)
SELECT c.course_name,
       ROUND(a.avg_marks, 2) AS class_avg,
       COUNT(*) FILTER (WHERE e.marks > a.avg_marks) AS above_avg
FROM courses c
JOIN avg_tbl a ON c.course_id = a.course_id
JOIN enrollments e ON c.course_id = e.course_id
GROUP BY c.course_id, c.course_name, a.avg_marks
ORDER BY c.course_name ASC;"""),
    ("3kp87zjigj6p", 2004, "Above their department average", """WITH dept_avg AS (
  SELECT dept_id, AVG(salary) AS avg_sal
  FROM employees
  WHERE dept_id IS NOT NULL
  GROUP BY dept_id
)
SELECT d.dept_name,
       e.name,
       e.salary,
       ROUND(e.salary - da.avg_sal, 0)::int AS above_by
FROM employees e
JOIN departments d ON e.dept_id = d.dept_id
JOIN dept_avg da ON e.dept_id = da.dept_id
WHERE e.salary > da.avg_sal
ORDER BY above_by DESC, e.name ASC;"""),
    ("lzwlqej0tg65", 2004, "Category revenue", """WITH prod_rev AS (
  SELECT p.category,
         p.product_name,
         SUM(oi.qty * oi.unit_price) AS revenue
  FROM order_items oi
  JOIN orders o ON oi.order_id = o.order_id
  JOIN products p ON oi.product_id = p.product_id
  WHERE o.status = 'Delivered'
  GROUP BY p.category, p.product_id, p.product_name
),
cat_rev AS (
  SELECT category,
         product_name,
         revenue,
         SUM(revenue) OVER (PARTITION BY category) AS category_revenue,
         RANK() OVER (PARTITION BY category ORDER BY revenue DESC) AS rnk
  FROM prod_rev
)
SELECT category, product_name, revenue, category_revenue
FROM cat_rev
WHERE rnk = 1
ORDER BY category ASC, product_name ASC;"""),
    ("vhpgfv1jcca6", 2003, "On Netflix and Prime", """db.movies.find(
  { streaming: { $all: ["Netflix", "Prime"] } },
  { _id: 0, title: 1, streaming: 1 }
).sort({ title: 1 });"""),
    ("5aouf76676qf", 2003, "A light watch", """db.movies.find(
  {
    runtime: { $gte: 100, $lte: 130 },
    genres: { $in: ["Comedy", "Family"] },
    streaming: { $ne: "Hotstar" }
  },
  { _id: 0, title: 1, genres: 1, runtime: 1, streaming: 1 }
).sort({ runtime: 1, title: 1 });"""),
    ("3c1gxpl382gx", 2003, "Best genres", """db.movies.aggregate([
  { $match: { status: "released" } },
  { $unwind: "$genres" },
  { $group: { _id: "$genres", movies: { $sum: 1 }, avg_rating: { $avg: "$rating" } } },
  { $match: { movies: { $gte: 2 } } },
  { $project: { _id: 1, movies: 1, avg_rating: { $round: ["$avg_rating", 2] } } },
  { $sort: { avg_rating: -1, _id: 1 } }
]);"""),
    ("6sbasuni11py", 2004, "Departments with no employees", """SELECT d.dept_id, d.dept_name
FROM departments d
LEFT JOIN employees e ON d.dept_id = e.dept_id
WHERE e.emp_id IS NULL
ORDER BY d.dept_id ASC;""")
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
print(f'BATCH 1 SUMMARY: {passed}/{len(SOLS)} passed')
