import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/json'}

SOLS = [
    ("cl39kt5qh9oh", 2003, "Department-Wise Salary Insights", """db.employees.aggregate([
  { $group: { _id: "$department", totalSalary: { $sum: "$salary" }, averageSalary: { $avg: "$salary" }, employeeCount: { $sum: 1 } } },
  { $project: { _id: 0, department: "$_id", totalSalary: 1, averageSalary: { $round: ["$averageSalary", 2] }, employeeCount: 1 } },
  { $match: { totalSalary: { $gt: 300000 } } },
  { $sort: { totalSalary: -1 } }
]);"""),
    ("llp417f0xcxc", 2003, "RentEasy – Property Listings", """db.properties.insertOne({
  _id: 1, title: "2BHK in Sector 21", rent: 18000,
  features: ["Furnished", "Balcony", "Parking"],
  landlord: { name: "Neha", phone: "9999999999" }
});
db.properties.updateOne({ _id: 1 }, { $addToSet: { features: "Gym Access" } });
db.properties.updateMany({ features: "Balcony" }, { $mul: { rent: 1.10 } });
db.properties.find();"""),
    ("gjvlgbvxpuue", 2003, "Mongo Lookup with 3 Tables", """db.employees.aggregate([
  { $lookup: { from: "departments", localField: "department_id", foreignField: "_id", as: "dept" } },
  { $unwind: "$dept" },
  { $lookup: { from: "projects", localField: "project_id", foreignField: "_id", as: "proj" } },
  { $unwind: "$proj" },
  { $project: { _id: 1, name: 1, department_name: "$dept.name", project_name: "$proj.name" } }
]);"""),
    ("b9aobxfmenvz", 2003, "Add Availability Field to All Books", """db.books.updateMany({}, { $set: { available: true } });
db.books.find();"""),
    ("1fryvdj2qr28", 2003, "Cafe sales pipeline", """db.orders.aggregate([
  { $match: { status: "Completed" } },
  { $unwind: "$items" },
  { $match: { "items.category": "Beverage" } },
  { $group: { _id: "$outlet_id", beverage_units: { $sum: "$items.qty" }, beverage_revenue: { $sum: "$items.line_total" }, avg_line_value: { $avg: "$items.line_total" } } },
  { $match: { beverage_revenue: { $gte: 450 } } },
  { $lookup: { from: "outlets", localField: "_id", foreignField: "_id", as: "out" } },
  { $unwind: "$out" },
  { $project: { _id: 0, outlet: "$out.name", city: "$out.city", beverage_units: 1, beverage_revenue: 1, avg_line_value: { $round: ["$avg_line_value", 2] } } },
  { $sort: { beverage_revenue: -1 } }
]);"""),
    ("a2y25emkqv1w", 2003, "Two-genre dramas", """db.movies.find({ genres: { $size: 2, $all: ["Drama"] } }, { _id: 0, title: 1, genres: 1 }).sort({ title: 1 });"""),
    ("bv0yp1ihiaxe", 2003, "Veg on a budget in Bengaluru", """db.restaurants.find(
  { city: "Bengaluru", veg_only: true, cost_for_two: { $lt: 1000 } },
  { _id: 0, name: 1, area: 1, rating: 1, cost_for_two: 1 }
).sort({ rating: -1, name: 1 });"""),
    ("bwhkcv4smos7", 2004, "Monthly revenue growth", """WITH m AS (
  SELECT EXTRACT(YEAR FROM o.order_date)::int AS order_year,
         EXTRACT(MONTH FROM o.order_date)::int AS order_month,
         SUM(oi.qty * oi.unit_price) AS revenue
  FROM orders o
  JOIN order_items oi ON o.order_id = oi.order_id
  WHERE o.status = 'Delivered'
  GROUP BY 1, 2
)
SELECT order_year, order_month, revenue,
       LAG(revenue) OVER (ORDER BY order_year, order_month) AS prev_revenue,
       revenue - LAG(revenue) OVER (ORDER BY order_year, order_month) AS growth
FROM m
ORDER BY order_year ASC, order_month ASC;"""),
    ("6j6vaadcufzm", 2004, "Net revenue after returns", """WITH m AS (
  SELECT EXTRACT(YEAR FROM o.order_date)::int AS order_year,
         EXTRACT(MONTH FROM o.order_date)::int AS order_month,
         COALESCE(SUM(CASE
           WHEN o.status = 'Delivered' THEN oi.qty * oi.unit_price
           WHEN o.status = 'Returned' THEN -(oi.qty * oi.unit_price)
           ELSE 0
         END), 0) AS net_revenue
  FROM orders o
  JOIN order_items oi ON o.order_id = oi.order_id
  GROUP BY 1, 2
)
SELECT order_year, order_month, net_revenue,
       net_revenue - LAG(net_revenue) OVER (ORDER BY order_year, order_month) AS change,
       SUM(net_revenue) OVER (ORDER BY order_year, order_month) AS running_net
FROM m
ORDER BY order_year ASC, order_month ASC;"""),
    ("ea6titx3hatq", 2004, "People you may know", """WITH edges AS (
  SELECT member_a AS u, member_b AS f FROM friendships
  UNION ALL
  SELECT member_b AS u, member_a AS f FROM friendships
),
mutuals AS (
  SELECT e1.u AS m1_id, e2.u AS m2_id, COUNT(*) AS mutual_friends
  FROM edges e1
  JOIN edges e2 ON e1.f = e2.f AND e1.u < e2.u
  WHERE NOT EXISTS (
    SELECT 1 FROM friendships f WHERE f.member_a = e1.u AND f.member_b = e2.u
  )
  GROUP BY e1.u, e2.u
  HAVING COUNT(*) >= 2
)
SELECT m1.name AS member_1, m2.name AS member_2, mu.mutual_friends
FROM mutuals mu
JOIN members m1 ON mu.m1_id = m1.member_id
JOIN members m2 ON mu.m2_id = m2.member_id
ORDER BY mu.mutual_friends DESC, m1.name ASC, m2.name ASC;"""),
    ("er2ru5wdrybw", 2004, "Top earner in each department", """WITH d_stats AS (
  SELECT d.dept_name, e.name, e.salary,
         RANK() OVER (PARTITION BY e.dept_id ORDER BY e.salary DESC) AS rnk,
         SUM(e.salary) OVER (PARTITION BY e.dept_id) AS dept_total
  FROM employees e
  JOIN departments d ON e.dept_id = d.dept_id
)
SELECT dept_name, name, salary,
       FLOOR(salary * 100.0 / dept_total)::int AS pct_of_dept_payroll
FROM d_stats
WHERE rnk = 1
ORDER BY pct_of_dept_payroll DESC, dept_name ASC, name ASC;"""),
    ("nozpjz7jei4h", 2004, "Payout reconciliation", """WITH earned_tbl AS (
  SELECT driver_id, SUM(fare) AS earned
  FROM rides
  WHERE status = 'Completed' AND ride_date BETWEEN '2026-10-05' AND '2026-10-11'
  GROUP BY driver_id
),
paid_tbl AS (
  SELECT driver_id, SUM(amount) AS paid
  FROM payouts
  WHERE week_start = '2026-10-05'
  GROUP BY driver_id
)
SELECT d.name,
       COALESCE(e.earned, 0) AS earned,
       COALESCE(p.paid, 0) AS paid,
       COALESCE(p.paid, 0) - COALESCE(e.earned, 0) AS difference,
       CASE
         WHEN e.earned IS NOT NULL AND p.paid IS NULL THEN 'Not paid'
         WHEN e.earned IS NULL AND p.paid IS NOT NULL THEN 'Paid without rides'
         WHEN COALESCE(p.paid, 0) <> COALESCE(e.earned, 0) THEN 'Mismatch'
         ELSE 'OK'
       END AS issue
FROM drivers d
LEFT JOIN earned_tbl e ON d.driver_id = e.driver_id
LEFT JOIN paid_tbl p ON d.driver_id = p.driver_id
WHERE e.earned IS NOT NULL OR p.paid IS NOT NULL
ORDER BY issue ASC, d.name ASC;"""),
    ("uvtyhmv5y856", 2003, "Busiest lead actors", """db.movies.aggregate([
  { $match: { status: "released" } },
  { $unwind: "$cast" },
  { $match: { "cast.role": "Lead" } },
  { $group: { _id: "$cast.name", lead_roles: { $sum: 1 }, avg_rating: { $avg: "$rating" } } },
  { $project: { _id: 1, lead_roles: 1, avg_rating: { $round: ["$avg_rating", 2] } } },
  { $sort: { lead_roles: -1, _id: 1 } },
  { $limit: 2 }
]);"""),
    ("vnksi9ndh5fw", 2003, "Customers with no orders", """db.customers.aggregate([
  { $lookup: { from: "orders", localField: "_id", foreignField: "customer_id", as: "cust_orders" } },
  { $match: { cust_orders: { $size: 0 } } },
  { $project: { _id: 0, name: 1, city: 1 } },
  { $sort: { name: 1 } }
]);"""),
    ("7v2r66fvkkyh", 2003, "Category sales", """db.orders.aggregate([
  { $match: { status: "Delivered" } },
  { $unwind: "$items" },
  { $group: { _id: { cat: "$items.category", oid: "$_id" }, units: { $sum: "$items.qty" }, revenue: { $sum: "$items.amount" } } },
  { $group: { _id: "$_id.cat", units: { $sum: "$units" }, revenue: { $sum: "$revenue" }, orders: { $sum: 1 } } },
  { $match: { revenue: { $gte: 5000 } } },
  { $sort: { revenue: -1, _id: 1 } }
]);"""),
    ("ts9i6qdoskg5", 2004, "Payroll share by department", """WITH tot AS (SELECT SUM(salary) AS company_total FROM employees),
depts AS (
  SELECT d.dept_name AS department,
         COUNT(e.emp_id) AS headcount,
         COALESCE(SUM(e.salary), 0) AS total_salary
  FROM departments d
  LEFT JOIN employees e ON d.dept_id = e.dept_id
  GROUP BY d.dept_id, d.dept_name
  UNION ALL
  SELECT 'Unassigned', COUNT(*), COALESCE(SUM(salary), 0)
  FROM employees
  WHERE dept_id IS NULL
)
SELECT department,
       headcount,
       total_salary,
       FLOOR(total_salary * 100.0 / (SELECT company_total FROM tot))::int AS pct_of_payroll
FROM depts
ORDER BY total_salary DESC, department ASC;"""),
    ("0cyhalrdgd37", 2004, "Section toppers", """WITH totals AS (
  SELECT s.section, s.name, COALESCE(SUM(e.marks), 0) AS total
  FROM students s
  LEFT JOIN enrollments e ON s.student_id = e.student_id
  GROUP BY s.student_id, s.section, s.name
),
ranked AS (
  SELECT section, name, total,
         DENSE_RANK() OVER (PARTITION BY section ORDER BY total DESC) AS section_rank
  FROM totals
)
SELECT section, name, total, section_rank
FROM ranked
WHERE section_rank = 1
ORDER BY section ASC, name ASC;"""),
    ("5tdhvfwju7qj", 2004, "When do people log in?", """WITH slots AS (
  SELECT u.username,
         CASE
           WHEN EXTRACT(HOUR FROM l.login_time) BETWEEN 5 AND 11 THEN 'Morning'
           WHEN EXTRACT(HOUR FROM l.login_time) BETWEEN 12 AND 16 THEN 'Afternoon'
           WHEN EXTRACT(HOUR FROM l.login_time) BETWEEN 17 AND 20 THEN 'Evening'
           ELSE 'Night'
         END AS time_slot
  FROM users u
  JOIN logins l ON u.user_id = l.user_id
),
counts AS (
  SELECT username, time_slot, COUNT(*) AS logins
  FROM slots
  GROUP BY username, time_slot
),
ranked AS (
  SELECT username, time_slot, logins,
         RANK() OVER (PARTITION BY username ORDER BY logins DESC) AS rnk
  FROM counts
)
SELECT username, time_slot, logins
FROM ranked
WHERE rnk = 1
ORDER BY username ASC, time_slot ASC;"""),
    ("un3zgzmi07t4", 2004, "The race for the top marks", """WITH ranked AS (
  SELECT c.course_id, c.course_name, e.marks,
         DENSE_RANK() OVER (PARTITION BY c.course_id ORDER BY e.marks DESC) AS rnk,
         MAX(e.marks) OVER (PARTITION BY c.course_id) AS max_m
  FROM courses c
  JOIN enrollments e ON c.course_id = e.course_id
  WHERE e.marks IS NOT NULL
)
SELECT course_name,
       MAX(marks) AS top_marks,
       MAX(CASE WHEN rnk = 2 THEN marks END) AS runner_up_marks,
       COUNT(*) FILTER (WHERE marks >= max_m - 10) AS close_contenders
FROM ranked
GROUP BY course_id, course_name
ORDER BY course_name ASC;"""),
    ("m8dfew9r52v2", 2004, "Who reports to whom", """SELECT e.name AS employee,
       COALESCE(m.name, 'No manager') AS manager,
       COALESCE(sm.name, 'No manager') AS skip_manager,
       (SELECT COUNT(*) FROM employees r WHERE r.manager_id = e.emp_id) AS direct_reports
FROM employees e
LEFT JOIN employees m ON e.manager_id = m.emp_id
LEFT JOIN employees sm ON m.manager_id = sm.emp_id
ORDER BY e.name ASC;"""),
    ("crzkybspm0dn", 2003, "Late-night dinner plans", """db.restaurants.find(
  {
    city: { $in: ["Delhi", "Mumbai"] },
    rating: { $gte: 4 },
    veg_only: { $ne: true },
    $or: [{ open_late: true }, { tags: "late-night" }]
  },
  { _id: 0, name: 1, city: 1, rating: 1, open_late: 1 }
).sort({ rating: -1, name: 1 });"""),
    ("7yhfcwq909k3", 2003, "Revenue by customer tier", """db.orders.aggregate([
  { $match: { status: "Delivered" } },
  { $addFields: { order_total: { $sum: "$items.amount" } } },
  { $lookup: { from: "customers", localField: "customer_id", foreignField: "_id", as: "cust" } },
  { $unwind: "$cust" },
  { $group: { _id: "$cust.tier", orders: { $sum: 1 }, revenue: { $sum: "$order_total" } } },
  { $sort: { revenue: -1 } }
]);"""),
    ("crefo7hn7bjj", 2003, "City scorecard", """db.restaurants.aggregate([
  { $group: { _id: "$city", restaurants: { $sum: 1 }, avg_cost: { $avg: "$cost_for_two" }, cheapest: { $min: "$cost_for_two" }, priciest: { $max: "$cost_for_two" } } },
  { $match: { restaurants: { $gte: 3 } } },
  { $project: { _id: 1, restaurants: 1, avg_cost: { $round: ["$avg_cost", 0] }, cheapest: 1, priciest: 1 } },
  { $sort: { avg_cost: -1, _id: 1 } }
]);"""),
    ("ad9jfeb724tg", 2004, "Referral leaderboard", """WITH ref_rev AS (
  SELECT c.referred_by AS ref_id,
         COUNT(DISTINCT c.customer_id) AS referred_count,
         COALESCE(SUM(CASE WHEN o.status = 'Delivered' THEN oi.qty * oi.unit_price ELSE 0 END), 0) AS referred_revenue
  FROM customers c
  LEFT JOIN orders o ON c.customer_id = o.customer_id
  LEFT JOIN order_items oi ON o.order_id = oi.order_id
  WHERE c.referred_by IS NOT NULL
  GROUP BY c.referred_by
)
SELECT r.name AS referrer, rr.referred_count, rr.referred_revenue
FROM ref_rev rr
JOIN customers r ON rr.ref_id = r.customer_id
ORDER BY rr.referred_revenue DESC, r.name ASC;"""),
    ("rw9zhijaz12f", 2004, "Advertiser status update", """UPDATE advertisers a
SET status = CASE
  WHEN EXISTS (SELECT 1 FROM payments_today p WHERE p.advertiser_id = a.advertiser_id) THEN
    CASE WHEN a.status = 'CHURN' THEN 'RESURRECT' ELSE 'EXISTING' END
  ELSE 'CHURN'
END;

INSERT INTO advertisers (advertiser_id, name, status)
SELECT p.advertiser_id, 'Unknown', 'NEW'
FROM payments_today p
WHERE NOT EXISTS (SELECT 1 FROM advertisers a WHERE a.advertiser_id = p.advertiser_id);

SELECT advertiser_id, name, status
FROM advertisers
ORDER BY advertiser_id ASC;"""),
    ("7w30att5jdkf", 2004, "Reaching 5000 in lifetime spend", """CREATE VIEW delivered_orders AS
SELECT o.order_id, o.customer_id, o.order_date, SUM(oi.qty * oi.unit_price) AS order_value
FROM orders o
JOIN order_items oi ON o.order_id = oi.order_id
WHERE o.status = 'Delivered'
GROUP BY o.order_id, o.customer_id, o.order_date;

WITH running AS (
  SELECT customer_id, order_id, order_date,
         LAG(order_date) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS prev_order_date,
         SUM(order_value) OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS lifetime_value
  FROM delivered_orders
),
reached AS (
  SELECT *, ROW_NUMBER() OVER (PARTITION BY customer_id ORDER BY order_date, order_id) AS rn
  FROM running
  WHERE lifetime_value >= 5000
)
SELECT c.name, r.order_id, r.order_date, r.prev_order_date, r.lifetime_value
FROM reached r
JOIN customers c ON r.customer_id = c.customer_id
WHERE r.rn = 1
ORDER BY r.order_date ASC, c.name ASC;"""),
    ("es4qy7diemhb", 2004, "Three days in a row", """WITH d AS (SELECT DISTINCT user_id, login_date FROM logins),
grp AS (
  SELECT user_id, login_date,
         login_date - (ROW_NUMBER() OVER (PARTITION BY user_id ORDER BY login_date))::int AS g
  FROM d
),
streaks AS (
  SELECT user_id, login_date,
         ROW_NUMBER() OVER (PARTITION BY user_id, g ORDER BY login_date) AS streak_day
  FROM grp
),
first_third AS (
  SELECT user_id, MIN(login_date) AS third_day
  FROM streaks
  WHERE streak_day = 3
  GROUP BY user_id
)
SELECT u.username, ft.third_day
FROM first_third ft
JOIN users u ON ft.user_id = u.user_id
ORDER BY u.username ASC;"""),
    ("vm41m83g86pl", 2004, "Gaps in course enrolment", """WITH missing AS (
  SELECT s.student_id, s.name, c.course_name
  FROM students s
  CROSS JOIN courses c
  WHERE NOT EXISTS (
    SELECT 1 FROM enrollments e WHERE e.student_id = s.student_id AND e.course_id = c.course_id
  )
)
SELECT name, course_name AS missing_course FROM missing
UNION ALL
SELECT s.name, 'All courses'
FROM students s
WHERE NOT EXISTS (SELECT 1 FROM missing m WHERE m.student_id = s.student_id)
ORDER BY name ASC, missing_course ASC;"""),
    ("sl4iuqkvrie1", 2003, "Review unpaid orders", """db.orders.updateMany({ status: { $ne: "Delivered" } }, { $unset: { coupon: "" } });
db.orders.updateMany({ "payment.paid": false }, { $set: { needs_review: true } });
db.orders.find(
  { $or: [{ coupon: { $exists: true } }, { needs_review: true }] },
  { _id: 0, order_no: 1, status: 1, coupon: 1, needs_review: 1 }
).sort({ order_no: 1 });"""),
    ("3wansmbsfdtn", 2003, "Onboarding a new outlet", """db.restaurants.updateOne({ name: "Sushi Sora" }, { $set: { rating: 4.0, tags: ["new"] } });
db.restaurants.insertOne({ name: "Idli Hub", city: "Bengaluru", cuisines: ["South Indian"], cost_for_two: 250, veg_only: true });
db.restaurants.updateOne({ name: "Idli Hub" }, { $set: { cost_for_two: 280 } });
db.restaurants.find(
  { $or: [{ cost_for_two: { $lt: 500 } }, { tags: "new" }] },
  { _id: 0, name: 1, city: 1, rating: 1, cost_for_two: 1 }
).sort({ name: 1 });"""),
    ("9tmdq9pgwcqs", 2003, "Consistently clean kitchens", """db.restaurants.updateMany(
  { "grades.0": { $exists: true }, grades: { $not: { $elemMatch: { grade: { $ne: "A" } } } } },
  { $addToSet: { tags: "hygiene-star" } }
);
db.restaurants.aggregate([
  { $match: { tags: "hygiene-star" } },
  { $project: { _id: "$name", inspections: { $size: "$grades" }, avg_score: { $round: [{ $avg: "$grades.score" }, 1] } } },
  { $sort: { avg_score: -1, _id: 1 } }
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
print(f'BATCH 4 SUMMARY: {passed}/{len(SOLS)} passed')
