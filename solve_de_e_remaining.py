import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/json'}
CID = 'b2dw0kdg00ss'

SOLS = [
    ("y9cm9at6wsjn", "[Day 8] Not streaming anywhere", """db.movies.updateMany({ status: "released", streaming: [] }, { $addToSet: { streaming: "Prime" } });
db.movies.find({ status: "released", year: { $lt: 2021 } }, { _id: 0, title: 1, streaming: 1 }).sort({ year: 1, title: 1 });"""),
    ("hggjinpa0nl1", "[Day 9] Page 2 of the Hindi screen", """db.movies.find({ status: "released", languages: "Hindi" }, { _id: 0, title: 1, rating: 1 }).sort({ rating: -1, title: 1 }).skip(2).limit(2);"""),
    ("nz7u443k7ber", "Mongo Lookup", """db.employees.aggregate([
  { $lookup: { from: "departments", localField: "department_id", foreignField: "_id", as: "dept" } },
  { $unwind: "$dept" },
  { $project: { _id: 0, name: 1, department_name: "$dept.name" } }
]);"""),
    ("shjj0xki9hrh", "Grouping Mongodb", """db.employees.aggregate([
  { $group: { _id: "$department", total_salary: { $sum: "$salary" }, average_salary: { $avg: "$salary" } } },
  { $project: { _id: 0, department: "$_id", total_salary: 1, average_salary: 1 } },
  { $sort: { department: 1 } }
]);"""),
    ("0izjsodhn1i1", "Department-Wise Salary Insights", """db.employees.aggregate([
  { $group: { _id: "$department", total_salary: { $sum: "$salary" }, average_salary: { $avg: "$salary" }, employee_count: { $sum: 1 } } },
  { $match: { average_salary: { $gte: 50000 } } },
  { $project: { _id: 0, department: "$_id", total_salary: 1, average_salary: { $round: ["$average_salary", 2] }, employee_count: 1 } },
  { $sort: { average_salary: -1 } }
]);"""),
    ("5w1f3yb7vhqf", "Mongo Lookup with 3 Tables", """db.employees.aggregate([
  { $lookup: { from: "departments", localField: "department_id", foreignField: "_id", as: "dept" } },
  { $unwind: "$dept" },
  { $lookup: { from: "projects", localField: "_id", foreignField: "employee_id", as: "proj" } },
  { $project: { _id: 0, name: 1, department_name: "$dept.name", projects: "$proj.project_name" } }
]);"""),
    ("geinousgyhbe", "Orders embedding", """db.customers.insertOne({
  name: "Anjali Verma",
  customer_id: "CUST101",
  email: "anjali@example.com",
  orders: [
    { order_id: "ORD501", order_date: ISODate("2023-01-15T00:00:00Z"), amount: 2500, items: [{ product: "Wireless Mouse", quantity: 1, price: 500 }, { product: "Keyboard", quantity: 1, price: 2000 }] },
    { order_id: "ORD502", order_date: ISODate("2023-02-10T00:00:00Z"), amount: 1500, items: [{ product: "Laptop Bag", quantity: 1, price: 1500 }] }
  ]
});"""),
    ("j2s9ts2kryif", "Mongo Aggr", """db.scores.aggregate([
  { $match: { semester: "Fall 2025" } },
  { $lookup: { from: "students", localField: "student_id", foreignField: "student_id", as: "student" } },
  { $unwind: "$student" },
  { $lookup: { from: "courses", localField: "course_id", foreignField: "course_id", as: "course" } },
  { $unwind: "$course" },
  { $group: { _id: "$student.name", courses: { $push: { course_name: "$course.course_name", score: "$score" } } } },
  { $project: { _id: 0, student_name: "$_id", courses: 1 } },
  { $sort: { student_name: 1 } }
]);"""),
    ("zkict5oqye3s", "RentEasy – Property Listings", """db.properties.insertOne({
  _id: 1, title: "2BHK in Sector 21", rent: 18000,
  features: ["Furnished", "Balcony", "Parking"],
  landlord: { name: "Neha", phone: "9999999999" }
});
db.properties.updateOne({ _id: 1 }, { $addToSet: { features: "Gym Access" } });
db.properties.updateMany({ features: "Balcony" }, { $mul: { rent: 1.10 } });"""),
    ("zijo6ijuix0f", "GPA and department", """db.students.updateMany({ department: "Mechanical", gpa: { $gt: 8 } }, { $set: { status: "Honors" } });"""),
    ("9yoc47bl4naz", "Delete many Products", """db.products.deleteMany({ inStock: false });"""),
    ("f9hs4anzzlko", "Delete and Update Employees Based on Salary", """db.employees.deleteMany({ salary: { $lt: 30000 } });
db.employees.updateMany({ salary: { $gt: 80000 } }, { $set: { bonus: 5000 } });"""),
    ("6xpf0a4sb43z", "Fix Mistaken Student Record", """db.students.updateOne({ roll_no: 12 }, { $set: { roll_no: 15 } });"""),
    ("lnjlnciwaigz", "Add Availability Field to All Books", """db.books.updateMany({}, { $set: { available: true } });"""),
    ("qga2ipe3vd9i", "New Student in SchoolDB", """db.students.insertOne({ name: "Amit", age: 15, grade: "10th", marks: [85, 90, 92] });"""),
    ("q2xv9aio66u1", "Find the first book", """db.books.findOne({ genre: "Science Fiction", isAvailable: true });"""),
    ("k3bg5picrml9", "Add Today’s Dinner Menu", """db.menu.insertOne({ day: "Today", meal: "Dinner", items: ["Paneer Butter Masala", "Roti", "Jeera Rice", "Gulab Jamun"] });"""),
    ("r4ep2mebj60f", "Saturday’s Movie Night", """db.weekend_plans.insertOne({ day: "Saturday", activity: "Movie Night", movie: "Inception", time: "8:00 PM" });"""),
    ("kgg4ecdfkwx5", "Home Routine", """db.routine.insertOne({ task: "Morning Yoga", time: "6:30 AM", completed: false });""")
]

for pgh, title, code in SOLS:
    url = f'https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true'
    for _ in range(3):
        try:
            req = urllib.request.Request(url, headers=HEADERS, data=json.dumps({'source_code': code, 'language_id': 2003}).encode(), method='PATCH')
            with urllib.request.urlopen(req) as resp:
                print('Submitted:', title)
                break
        except Exception as e:
            if '429' in str(e):
                time.sleep(3)
            else:
                print('ERR', title, e)
                break
    time.sleep(0.8)

time.sleep(6)

asgs = []
offset = 0
while True:
    url = f'https://my.newtonschool.co/api/v2/course/h/{CID}/assignment/all/?limit=50&offset={offset}'
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
        data = json.loads(resp.read().decode())
        asgs.extend(data.get('results', []))
        if not data.get('next'):
            break
        offset += 50

tot = sol = 0
for a in asgs:
    for q in a.get('assignment_questions', []):
        tot += 1
        if (q.get('attempt_status') == 3) or (q.get('earned_points', 0) >= q.get('earnable_points', 1) and q.get('earnable_points', 1) > 0):
            sol += 1
pct = (sol / tot * 100) if tot else 0
print(f'FINAL DE - E ({CID}): {sol}/{tot} ({pct:.2f}%)')
