import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/json'}

SOLS = [
    ("w17v1fokt5zh", 2003, "New inspection for Tandoor Tales", """db.restaurants.updateOne(
  { name: "Tandoor Tales" },
  { $push: { grades: { year: 2026, score: 89, grade: "A" } }, $set: { rating: 3.9 } }
);
db.restaurants.aggregate([
  { $match: { "grades.grade": "A" } },
  { $project: { _id: 0, name: 1, rating: 1, inspections: { $size: "$grades" } } },
  { $sort: { inspections: -1, name: 1 } }
]);"""),
    ("lve9thq7sn2q", 2004, "Revenue per customer", """SELECT c.name,
       COUNT(DISTINCT o.order_id) AS delivered_orders,
       SUM(oi.qty * oi.unit_price) AS revenue
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.status = 'Delivered'
GROUP BY c.customer_id, c.name
ORDER BY revenue DESC, c.name ASC;"""),
    ("fkqdkualjfat", 2004, "3-ride moving average fare", """SELECT d.name, r.ride_id, r.ride_date, r.fare,
       ROUND(AVG(r.fare) OVER (PARTITION BY d.driver_id ORDER BY r.ride_date, r.ride_id ROWS BETWEEN 2 PRECEDING AND CURRENT ROW), 2) AS moving_avg_fare
FROM drivers d
JOIN rides r ON d.driver_id = r.driver_id
WHERE r.status = 'Completed'
ORDER BY d.name ASC, r.ride_date ASC, r.ride_id ASC;"""),
    ("g8ji2f7sx4gh", 2004, "Managers with a team", """SELECT m.name AS manager,
       COUNT(e.emp_id) AS direct_reports,
       ROUND(AVG(e.salary), 0)::int AS team_avg_salary,
       CASE WHEN m.salary > MAX(e.salary) THEN 'Yes' ELSE 'No' END AS earns_most
FROM employees m
JOIN employees e ON e.manager_id = m.emp_id
GROUP BY m.emp_id, m.name, m.salary
ORDER BY direct_reports DESC, m.name ASC;"""),
    ("4zjh8mctppem", 2004, "Marks sheet", """SELECT s.name,
       MAX(CASE WHEN e.course_id = 'C1' THEN e.marks END) AS dbms,
       MAX(CASE WHEN e.course_id = 'C2' THEN e.marks END) AS dsa,
       MAX(CASE WHEN e.course_id = 'C3' THEN e.marks END) AS web_dev,
       MAX(CASE WHEN e.course_id = 'C4' THEN e.marks END) AS maths
FROM students s
JOIN enrollments e ON s.student_id = e.student_id
GROUP BY s.student_id, s.name
ORDER BY s.name ASC;"""),
    ("bmfk5rcaduki", 2004, "Office cities vs home cities", """WITH emp_c AS (
  SELECT city, COUNT(*) AS employees FROM employees GROUP BY city
),
off_c AS (
  SELECT location AS city, COUNT(*) AS offices FROM departments GROUP BY location
)
SELECT e.city, e.employees, o.offices
FROM emp_c e
JOIN off_c o ON e.city = o.city
ORDER BY e.city ASC;"""),
    ("j8hfkstj675f", 2003, "Missing box office", """db.movies.find(
  { $or: [{ box_office: { $exists: false } }, { status: "upcoming" }] },
  { _id: 0, title: 1, year: 1, status: 1 }
).sort({ title: 1 });"""),
    ("zjz0jseza716", 2003, "Not so budget anymore", """db.restaurants.updateMany({ cost_for_two: { $gt: 800 } }, { $pull: { tags: "budget" } });
db.restaurants.find({ tags: "budget" }, { _id: 0, name: 1, cost_for_two: 1, tags: 1 }).sort({ name: 1 });"""),
    ("0gavee3v0lac", 2003, "Not streaming anywhere", """db.movies.updateMany({ status: "released", streaming: { $size: 0 } }, { $addToSet: { streaming: "Prime" } });
db.movies.find({ status: "released", year: { $lt: 2021 } }, { _id: 0, title: 1, streaming: 1 }).sort({ year: 1, title: 1 });"""),
    ("vavdo4f5gvwc", 2004, "Best sellers in each category", """WITH prod_sales AS (
  SELECT p.category, p.product_name, SUM(oi.qty) AS units_sold
  FROM order_items oi
  JOIN orders o ON oi.order_id = o.order_id
  JOIN products p ON oi.product_id = p.product_id
  WHERE o.status = 'Delivered'
  GROUP BY p.category, p.product_id, p.product_name
),
ranked AS (
  SELECT category, product_name, units_sold,
         DENSE_RANK() OVER (PARTITION BY category ORDER BY units_sold DESC) AS sales_rank
  FROM prod_sales
)
SELECT category, product_name, units_sold, sales_rank
FROM ranked
WHERE sales_rank <= 2
ORDER BY category ASC, sales_rank ASC, product_name ASC;"""),
    ("itqfpkk5o8ry", 2004, "Customer conversion funnel", """WITH cust_stats AS (
  SELECT c.customer_id,
         COUNT(o.order_id) AS total_orders,
         COUNT(o.order_id) FILTER (WHERE o.status = 'Delivered') AS deliv_orders
  FROM customers c
  LEFT JOIN orders o ON c.customer_id = o.customer_id
  GROUP BY c.customer_id
),
tot AS (SELECT COUNT(*) AS n FROM customers)
SELECT 'Signed up' AS stage, COUNT(*) AS users, FLOOR(COUNT(*) * 100.0 / (SELECT n FROM tot))::int AS pct_of_signups FROM cust_stats
UNION ALL
SELECT 'Ordered', COUNT(*) FILTER (WHERE total_orders >= 1), FLOOR(COUNT(*) FILTER (WHERE total_orders >= 1) * 100.0 / (SELECT n FROM tot))::int FROM cust_stats
UNION ALL
SELECT 'Delivered', COUNT(*) FILTER (WHERE deliv_orders >= 1), FLOOR(COUNT(*) FILTER (WHERE deliv_orders >= 1) * 100.0 / (SELECT n FROM tot))::int FROM cust_stats
UNION ALL
SELECT 'Repeat buyer', COUNT(*) FILTER (WHERE deliv_orders >= 2), FLOOR(COUNT(*) FILTER (WHERE deliv_orders >= 2) * 100.0 / (SELECT n FROM tot))::int FROM cust_stats;"""),
    ("5vsijh4hodk5", 2004, "Orders by status", """SELECT status,
       COUNT(*) AS orders,
       FLOOR(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER ())::int AS pct_of_orders
FROM orders
GROUP BY status
ORDER BY orders DESC, status ASC;"""),
    ("p0d3af88d01y", 2004, "Out-earning the manager", """SELECT e.name AS employee,
       e.salary AS employee_salary,
       m.name AS manager,
       m.salary AS manager_salary,
       (e.salary - m.salary) AS earns_more_by
FROM employees e
JOIN employees m ON e.manager_id = m.emp_id
WHERE e.salary > m.salary
ORDER BY earns_more_by DESC, e.name ASC;"""),
    ("gh66jmrrarsh", 2004, "Reusable department summary", """CREATE VIEW dept_summary AS
SELECT d.dept_name,
       COUNT(e.emp_id) AS headcount,
       ROUND(AVG(e.salary), 0)::int AS avg_salary
FROM departments d
LEFT JOIN employees e ON d.dept_id = e.dept_id
GROUP BY d.dept_id, d.dept_name;

SELECT dept_name, headcount, avg_salary
FROM dept_summary
WHERE avg_salary > 100000
ORDER BY avg_salary DESC;"""),
    ("ntsimqfvtyv7", 2003, "Tag Gold customers' orders", """db.orders.updateMany({ customer_id: { $in: ["C1", "C3"] } }, { $addToSet: { tags: "loyal" } });
db.orders.find({ tags: "loyal" }, { _id: 0, order_no: 1, tags: 1 }).sort({ order_no: 1 });"""),
    ("b6ulhyfrk8g1", 2003, "Page 2 of the Hindi screen", """db.movies.find({ status: "released", languages: "Hindi" }, { _id: 0, title: 1, rating: 1 })
  .sort({ rating: -1, title: 1 }).skip(2).limit(2);"""),
    ("5k7b6az0rdk9", 2003, "Purge cancelled orders", """db.orders.deleteMany({ status: "Cancelled" });
db.orders.aggregate([
  { $group: { _id: "$payment.mode", orders: { $sum: 1 } } },
  { $sort: { orders: -1, _id: 1 } }
]);"""),
    ("8wlcl2kqrad7", 2004, "Day-1 retention", """SELECT COUNT(*) AS total_users,
       COUNT(*) FILTER (WHERE EXISTS (
         SELECT 1 FROM logins l WHERE l.user_id = u.user_id AND l.login_date = u.joined_on + 1
       )) AS retained_users,
       ROUND(100.0 * COUNT(*) FILTER (WHERE EXISTS (
         SELECT 1 FROM logins l WHERE l.user_id = u.user_id AND l.login_date = u.joined_on + 1
       )) / COUNT(*), 1) AS retention_pct
FROM users u;"""),
    ("swd6r1dmxrii", 2004, "Longest login streak", """WITH d AS (
  SELECT DISTINCT user_id, login_date FROM logins
),
grp AS (
  SELECT user_id, login_date,
         login_date - (ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date))::int AS g
  FROM d
),
streaks AS (
  SELECT user_id, COUNT(*) AS streak
  FROM grp
  GROUP BY user_id, g
)
SELECT u.username, MAX(s.streak) AS longest_streak
FROM streaks s
JOIN users u ON s.user_id = u.user_id
GROUP BY u.user_id, u.username
ORDER BY longest_streak DESC, u.username ASC;"""),
    ("oue9gsynsuui", 2004, "Riders who switch drivers", """WITH multi AS (
  SELECT rider_id
  FROM rides
  WHERE status = 'Completed'
  GROUP BY rider_id
  HAVING COUNT(DISTINCT driver_id) > 1
)
SELECT r.rider_id, d.name, COUNT(*) AS rides
FROM rides r
JOIN multi m ON r.rider_id = m.rider_id
JOIN drivers d ON r.driver_id = d.driver_id
WHERE r.status = 'Completed'
GROUP BY r.rider_id, d.driver_id, d.name
ORDER BY r.rider_id ASC, rides DESC, d.name ASC;"""),
    ("w4d9n8o9kgn7", 2004, "Salary ladder in each department", """SELECT dept_id,
       name,
       salary,
       DENSE_RANK() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS pay_rank,
       salary - LEAD(salary) OVER (PARTITION BY dept_id ORDER BY salary DESC, name ASC) AS gap_to_next
FROM employees
WHERE dept_id IN (1, 2)
ORDER BY dept_id ASC, pay_rank ASC, name ASC;"""),
    ("y9oc2x512b5u", 2004, "Salary revision with a correction", """BEGIN;
UPDATE employees SET salary = salary * 1.10 WHERE dept_id = 1;
SAVEPOINT before_data;
UPDATE employees SET salary = salary * 1.50 WHERE dept_id = 2;
ROLLBACK TO SAVEPOINT before_data;
UPDATE employees SET salary = salary * 1.05 WHERE dept_id = 2;
COMMIT;
SELECT dept_id, COUNT(*) AS headcount, SUM(salary) AS total_salary
FROM employees
WHERE dept_id IN (1, 2)
GROUP BY dept_id
ORDER BY dept_id ASC;"""),
    ("ze0jt6awhmqa", 2003, "Not yet reviewed", """db.restaurants.find(
  { $or: [{ grades: { $size: 0 } }, { rating: { $exists: false } }] },
  { _id: 0, name: 1, city: 1, cost_for_two: 1 }
).sort({ name: 1 });"""),
    ("kbpoezvyvnzd", 2003, "Ratings stored as text", """db.restaurants.aggregate([
  { $match: { rating: { $type: "number" } } },
  { $group: { _id: "$city", rated: { $sum: 1 }, avg_rating: { $avg: "$rating" } } },
  { $project: { _id: 1, rated: 1, avg_rating: { $round: ["$avg_rating", 2] } } },
  { $sort: { _id: 1 } }
]);"""),
    ("erll5r34z4jr", 2003, "Top inspection result in 2025", """db.restaurants.find(
  { grades: { $elemMatch: { year: 2025, grade: "A", score: { $gte: 90 } } } },
  { _id: 0, name: 1, city: 1, grades: 1 }
).sort({ name: 1 });"""),
    ("vehkrd4dgtkv", 2004, "Second order within 30 days", """WITH ranked AS (
  SELECT customer_id, order_date,
         ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date ASC, order_id ASC) AS rn
  FROM orders
  WHERE status = 'Delivered'
),
paired AS (
  SELECT r1.customer_id,
         r1.order_date AS first_order,
         r2.order_date AS second_order
  FROM ranked r1
  JOIN ranked r2 ON r1.customer_id = r2.customer_id AND r1.rn = 1 AND r2.rn = 2
)
SELECT c.name,
       p.first_order,
       p.second_order,
       CASE WHEN p.second_order - p.first_order <= 30 THEN 'Yes' ELSE 'No' END AS within_30_days
FROM paired p
JOIN customers c ON p.customer_id = c.customer_id
ORDER BY p.second_order ASC, c.name ASC;"""),
    ("4mqm3dd3ji6k", 2004, "Loyal rider-driver pairs", """SELECT d.name AS driver,
       r.rider_id,
       COUNT(*) AS rides_together
FROM rides r
JOIN drivers d ON r.driver_id = d.driver_id
WHERE r.status = 'Completed'
GROUP BY d.driver_id, d.name, r.rider_id
HAVING COUNT(*) >= 2
   AND COUNT(*) FILTER (WHERE r.rating IS NOT NULL AND r.rating < 4) = 0
ORDER BY rides_together DESC, d.name ASC;"""),
    ("xu73y4v610b8", 2004, "Second highest salary", """WITH distinct_sal AS (
  SELECT DISTINCT dept_id, salary
  FROM employees
  WHERE dept_id IS NOT NULL
),
ranked AS (
  SELECT dept_id, salary,
         DENSE_RANK() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS rnk
  FROM distinct_sal
)
SELECT d.dept_name, r.salary AS second_highest
FROM ranked r
JOIN departments d ON r.dept_id = d.dept_id
WHERE r.rnk = 2
ORDER BY d.dept_name ASC;"""),
    ("ri15ayn9fqyj", 2004, "Spend by category, side by side", """SELECT c.name,
       COALESCE(SUM(oi.qty * oi.unit_price) FILTER (WHERE p.category = 'Electronics'), 0) AS electronics,
       COALESCE(SUM(oi.qty * oi.unit_price) FILTER (WHERE p.category = 'Stationery'), 0) AS stationery,
       COALESCE(SUM(oi.qty * oi.unit_price) FILTER (WHERE p.category = 'Home'), 0) AS home,
       SUM(oi.qty * oi.unit_price) AS total
FROM customers c
JOIN orders o ON c.customer_id = o.customer_id
JOIN order_items oi ON o.order_id = oi.order_id
JOIN products p ON oi.product_id = p.product_id
WHERE o.status = 'Delivered'
GROUP BY c.customer_id, c.name
ORDER BY total DESC, c.name ASC;"""),
    ("mdkvdgkzwwej", 2004, "Failures by section", """WITH failed_stu AS (
  SELECT DISTINCT student_id
  FROM enrollments
  WHERE marks < 40
)
SELECT s.section,
       COUNT(*) AS students,
       COUNT(fs.student_id) AS with_fail
FROM students s
LEFT JOIN failed_stu fs ON s.student_id = fs.student_id
GROUP BY s.section
ORDER BY s.section ASC;""")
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
print(f'BATCH 3 SUMMARY: {passed}/{len(SOLS)} passed')
