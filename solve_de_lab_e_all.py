import os
import json
import time
import urllib.request
import urllib.error

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {
    'Authorization': f'Bearer {TOKEN}',
    'User-Agent': 'Mozilla/5.0',
    'Content-Type': 'application/json',
}

SOLUTIONS = [
    # [0] Movies Rating Sorting Mongo DB
    ('uco2hf7y19ch', 2003, 'db.movies.find({ genre: "Sci-Fi" }, { _id: 0, title: 1, rating: 1, release_year: 1 }).sort({ rating: -1, release_year: -1 });'),
    # [1] Mongo DB Business sorting
    ('2vnwvyy0u6yk', 2003, 'db.booksales.find({}, { _id: 0, title: 1, author: 1, copies_sold: 1 }).sort({ copies_sold: -1, title: 1 });'),
    # [2] Total revenue for category
    ('tzxd9pijhr6f', 2003, 'db.sales.aggregate([\n  { $group: { _id: "$category", totalRevenue: { $sum: { $multiply: ["$quantity", "$price"] } } } },\n  { $project: { _id: 0, category: "$_id", totalRevenue: 1 } },\n  { $sort: { category: 1 } }\n]);'),
    # [3] Customers and their Orders
    ('jyruipt6a8m9', 2003, 'db.customers.aggregate([\n  { $lookup: { from: "orders", localField: "_id", foreignField: "customer_id", as: "order" } },\n  { $unwind: "$order" },\n  { $match: { "order.status": "Delivered" } },\n  { $group: { _id: "$city", totalDeliveredAmount: { $sum: "$order.amount" } } },\n  { $project: { _id: 0, city: "$_id", totalDeliveredAmount: 1 } },\n  { $sort: { totalDeliveredAmount: -1 } }\n]);'),
    # [4] University Student Grouping Mongo DB
    ('4048uffvy15p', 2003, 'db.courses.aggregate([\n  { $lookup: { from: "students", localField: "student_id", foreignField: "_id", as: "student" } },\n  { $unwind: "$student" },\n  { $project: { _id: 0, course_name: 1, student_name: "$student.name", email: "$student.email" } }\n]);'),
    # [5] Analysing order using Mongo Group
    ('4vz4dpqdr1li', 2003, 'db.orders.aggregate([\n  { $group: { _id: "$customer_id", total_spent: { $sum: "$price" } } },\n  { $project: { _id: 0, total_spent: 1, customer_id: "$_id" } },\n  { $sort: { total_spent: -1 } }\n]);'),
    # [6] Look Up Mongo stores
    ('q4sy47mmfaoc', 2003, 'db.orders.aggregate([\n  { $lookup: { from: "customers", localField: "customer_id", foreignField: "_id", as: "cust" } },\n  { $unwind: "$cust" },\n  { $project: { _id: 0, book_title: 1, price: 1, customer_name: "$cust.name", email: "$cust.email" } }\n]);'),
    # [7] Ecom Aggregation
    ('dq7g5beboqt7', 2003, 'db.orders.aggregate([\n  { $match: { status: "delivered", order_date: { $gte: ISODate("2025-01-01T00:00:00Z"), $lt: ISODate("2026-01-01T00:00:00Z") } } },\n  { $project: { month: { $month: "$order_date" }, order_rev: { $reduce: { input: "$items", initialValue: 0, in: { $add: ["$$value", { $multiply: ["$$this.quantity", "$$this.price"] }] } } } } },\n  { $group: { _id: "$month", total_orders: { $sum: 1 }, total_revenue: { $sum: "$order_rev" } } },\n  { $project: { _id: 0, month: "$_id", total_orders: 1, total_revenue: 1 } },\n  { $sort: { month: 1 } }\n]);'),
    # [8] Users with Cities
    ('9q4rw11n7bg9', 2003, 'db.users.aggregate([\n  { $lookup: { from: "cities", localField: "city_id", foreignField: "_id", as: "city_info" } },\n  { $unwind: "$city_info" }\n]);'),
    # [9] Orders Sum
    ('4xx2577occp6', 2003, 'db.orders.aggregate([\n  { $group: { _id: "$customer", totalAmountSpent: { $sum: "$amount" }, deliveredOrderCount: { $sum: { $cond: [{ $eq: ["$status", "Delivered"] }, 1, 0] } }, maxOrderAmount: { $max: "$amount" } } },\n  { $project: { _id: 0, customer: "$_id", totalAmountSpent: 1, deliveredOrderCount: 1, maxOrderAmount: 1 } },\n  { $sort: { customer: 1 } }\n]);'),
    # [10] Category Avg
    ('qct5hvivysr5', 2003, 'db.products.aggregate([\n  { $group: { _id: "$category", averagePrice: { $avg: "$price" } } },\n  { $project: { _id: 0, category: "$_id", averagePrice: 1 } },\n  { $sort: { category: 1 } }\n]);'),
    # [11] Books and Borrow
    ('q8zivlagwp24', 2003, 'db.students.insertOne({ name: "Luna Lovegood", house: "Ravenclaw", borrowed_books: [] });\ndb.books.insertMany([\n  { title: "Quidditch Through the Ages", available_copies: 4 },\n  { title: "Fantastic Beasts", available_copies: 3 }\n]);\nvar book = db.books.findOne({ title: "Fantastic Beasts" });\ndb.students.updateOne({ name: "Luna Lovegood" }, { $push: { borrowed_books: book._id } });\ndb.books.updateOne({ _id: book._id }, { $inc: { available_copies: -1 } });\ndb.students.find();'),
    # [14] Hermione Granger HOGWARTS
    ('0erw304uu5i2', 2003, 'db.students.updateOne({ student_id: "S101", "spells.spell_name": "Alohomora" }, { $set: { "spells.$.level": 5 } });\ndb.students.find();'),
    # [16] Use $nor to Filter Employees
    ('0eqyewmzy40x', 2003, 'db.employees.find({ $nor: [{ department: "Sales" }, { age: { $gt: 25 } }] }, { _id: 0, name: 1, age: 1, department: 1 });'),
    # [17] Update Cricket Player Scores
    ('il5e2b26gdjt', 2003, 'db.players.updateMany({}, { $min: { score: 100 } });\ndb.players.find({}, { _id: 0, name: 1, team: 1, score: 1 }).sort({ score: -1 }).limit(5);'),
    # [18] Find min and rename
    ('99wl8q95u7fw', 2003, 'db.employees.updateMany({}, { $min: { score: 60 }, $rename: { dept: "department" } });\ndb.employees.find({}, { _id: 0, name: 1, department: 1, score: 1 });'),
    # [19] Update Employee Experience and Salary
    ('tyhj7s3gmahh', 2003, 'db.employees.updateMany({}, { $min: { experience: 2 }, $mul: { salary: 1.1 } });\ndb.employees.find({}, { _id: 0, name: 1, experience: 1, salary: 1 });'),
    # [20] Update Phone in MongoDB
    ('2nynfal9fkyx', 2003, 'db.patients.updateOne({ name: "Sunil", department: "Cardiology" }, { $set: { "contact.phone": "9876543210" } });\ndb.patients.find({ name: "Sunil", department: "Cardiology" });'),
    # [21] Checking Field Existence and Age Conditions
    ('srwmdg4sq5si', 2003, 'db.users.find({ middleName: { $exists: true }, age: { $mod: [5, 0] } }, { _id: 0, name: 1, middleName: 1, age: 1 });'),
    # [22] Bulk Update Vehicle Availability
    ('fpavxw5k7irg', 2003, 'db.vehicles.updateMany({ company: "Toyota" }, { $set: { isAvailable: true } });\ndb.vehicles.find();'),
    # [23] Filter Users by Age and Tag Count
    ('est833vx3ntg', 2003, 'db.users.find({ age: { $gte: 30 }, tags: { $size: 3 } }, { _id: 0, name: 1, age: 1, tags: 1 });'),
    # [24] Mongo Query: Find
    ('ejdnag19s0yd', 2003, 'db.users.find();'),
    # [26] Retrieve Eligible Students for Mentoring in universityDB
    ('b5i8j5hkpe81', 2003, 'db.books.findOne({ genre: "Classic", isAvailable: true });'),
    # [27] Remove a Transferred Student from Your Batch
    ('4wm574xucykw', 2003, 'db.alan_turing_batch.deleteOne({ name: "Martha Shrivastava" });\ndb.alan_turing_batch.find();'),
    # [28] Weekly Meal Plan
    ('qmqlexmc3jfx', 2003, 'db.weekly_meals.insertOne({ day: "Monday", breakfast: "Oatmeal with fruits", lunch: "Grilled chicken salad", dinner: "Vegetable soup", special_note: "Healthy start of the week" });\ndb.weekly_meals.find();'),
    # [29] Fitness Log
    ('styi45lmam2b', 2003, 'db.fitness_log.insertOne({ day: "Wednesday", exercise: "Leg workout", duration: 60, special_focus: "Leg day" });\ndb.fitness_log.find();'),
    # [30] Outfits for week
    ('c4mxj0j6zr0v', 2003, 'db.weekly_outfits.insertOne({ day: "Tuesday", attire: "Kurta Pajama", footwear: "Kolhapuri sandals", special_about_today: "traditional day" });\ndb.weekly_outfits.updateOne({ day: "Tuesday" }, { $set: { accessories: "Watch" } });\ndb.weekly_outfits.find();'),
    # [32] Common Students in Two Clubs
    ('yjmye2upnxxl', 2004, 'SELECT s.student_name FROM science_club s INNER JOIN math_club m ON s.student_id = m.student_id;'),
    # [33] Extract Email Domain
    ('hkb2x6m5oqp0', 2004, "SELECT username, LOWER(REGEXP_REPLACE(SPLIT_PART(email, '@', 2), '^.*?([^.]+\\.[^.]+)$', '\\1')) AS email_domain FROM users ORDER BY user_id;"),
]

def submit(pgh, lang_id, code):
    url = f'https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true'
    body = json.dumps({'source_code': code, 'language_id': lang_id}).encode('utf-8')
    req = urllib.request.Request(url, data=body, headers=HEADERS, method='PATCH')
    for attempt in range(4):
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.status, json.loads(resp.read().decode('utf-8'))
        except urllib.error.HTTPError as e:
            if e.code == 429:
                time.sleep(3 + attempt * 2)
                continue
            return e.code, e.read().decode('utf-8')
        except Exception as e:
            return 0, str(e)
    return 429, 'rate limited'

def check_status():
    total = 0
    solved = 0
    unsolved = []
    for offset in [0, 50]:
        url = f'https://my.newtonschool.co/api/v2/course/h/1wqneet9et8v/assignment/all/?limit=50&offset={offset}'
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode('utf-8'))
        for q in data.get('results', []):
            total += 1
            is_solved = (q.get('attempt_status') == 3) or (
                q.get('earned_points', 0) >= q.get('earnable_points', 1) and q.get('earnable_points', 1) > 0
            )
            if is_solved:
                solved += 1
            else:
                unsolved.append((q.get('title'), q.get('hash')))
    return solved, total, unsolved

for idx, (pgh, lang_id, code) in enumerate(SOLUTIONS):
    status, resp = submit(pgh, lang_id, code)
    print(f'[{idx+1}/{len(SOLUTIONS)}] {pgh} -> HTTP {status}', flush=True)
    time.sleep(0.9)

time.sleep(3)
solved, total, unsolved = check_status()
pct = (solved / total * 100) if total else 0
print(f'\nStatus: {solved}/{total} ({pct:.2f}%)', flush=True)
print(f'Remaining unsolved ({len(unsolved)}):', unsolved, flush=True)
