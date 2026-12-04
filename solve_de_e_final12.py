import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/json'}
CID = 'b2dw0kdg00ss'

SOLS = [
    ("zijo6ijuix0f", "GPA and department", """db.students.find({ department: "Biotechnology", gpa: { $gte: 3.8 } });"""),
    ("9yoc47bl4naz", "Delete many Products", """db.products.deleteMany({ category: "Electronics", inStock: false });
db.products.find();"""),
    ("f9hs4anzzlko", "Delete and Update Employees Based on Salary", """db.employees.deleteMany({ salary: { $lt: 40000 } });
db.employees.updateMany({}, { $inc: { salary: 5000 } });
db.employees.find();"""),
    ("6xpf0a4sb43z", "Fix Mistaken Student Record", """db.students.updateOne(
  { name: "Riya", year: 3, department: "Computer Science" },
  { $set: { year: 4 } }
);
db.students.find({ name: "Riya" });"""),
    ("k3bg5picrml9", "Add Today’s Dinner Menu", """db.pushpa_devi_dining_hall.insertOne({
  meal_name: "dinner",
  starter: "fruit salad",
  main_course: "mexican bread and humus",
  dessert: "tiramisu",
  drink: "diet coke"
});
db.pushpa_devi_dining_hall.find();"""),
    ("r4ep2mebj60f", "Saturday’s Movie Night", """db.weekend_plans.insertOne({
  day: "Saturday",
  activity: "Movie night",
  location: "Cinepolis Mall",
  special_about_today: "friends gathering"
});
db.weekend_plans.find();"""),
    ("kgg4ecdfkwx5", "Home Routine", """db.home_routine.insertOne({
  day: "Sunday",
  task: "Full house cleaning",
  duration: 120,
  special_about_today: "deep cleaning day"
});
db.home_routine.find();"""),
    ("geinousgyhbe", "Orders embedding", """db.customers.insertOne({
  name: "Anjali Verma",
  customer_id: "C101",
  orders: [
    { order_id: "O5001", date: "2025-10-10", total: 1200 },
    { order_id: "O5002", date: "2025-10-12", total: 800 }
  ]
});
db.customers.find();"""),
    ("zkict5oqye3s", "RentEasy – Property Listings", """db.properties.insertOne({
  _id: 1,
  title: "2BHK in Sector 21",
  rent: 18000,
  features: ["Furnished", "Balcony", "Parking"],
  landlord: { name: "Neha", phone: "9999999999" }
});
db.properties.updateOne({ _id: 1 }, { $addToSet: { features: "Gym Access" } });
db.properties.updateMany({ features: "Balcony" }, { $mul: { rent: 1.1 } });
db.properties.find();"""),
    ("0izjsodhn1i1", "Department-Wise Salary Insights", """db.employees.aggregate([
  { $lookup: { from: "departments", localField: "department_id", foreignField: "_id", as: "dept" } },
  { $unwind: "$dept" },
  { $group: { _id: "$dept.department_name", total_salary: { $sum: "$salary" }, average_salary: { $avg: "$salary" }, employee_count: { $sum: 1 } } },
  { $match: { total_salary: { $gt: 300000 } } },
  { $project: { _id: 0, department: "$_id", total_salary: 1, average_salary: { $round: ["$average_salary", 2] }, employee_count: 1 } },
  { $sort: { total_salary: -1 } }
]);"""),
    ("nz7u443k7ber", "Mongo Lookup", """db.employees.aggregate([
  { $lookup: { from: "departments", localField: "department_id", foreignField: "_id", as: "dept" } },
  { $unwind: "$dept" },
  { $project: { _id: 0, name: 1, department_name: "$dept.department_name" } }
]);"""),
    ("5w1f3yb7vhqf", "Mongo Lookup with 3 Tables", """db.employees.aggregate([
  { $lookup: { from: "departments", localField: "department_id", foreignField: "_id", as: "dept" } },
  { $unwind: "$dept" },
  { $lookup: { from: "projects", localField: "_id", foreignField: "employee_id", as: "proj" } },
  { $project: { _id: 0, name: 1, department_name: "$dept.department_name", projects: "$proj.project_name" } }
]);""")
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
    time.sleep(1.0)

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
