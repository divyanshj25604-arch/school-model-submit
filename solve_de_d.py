import os
import urllib.request, json, time

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/json'}
CID = "iwifu91eaccy"

# Solutions for MongoDB questions in DE - D
# Notice that for mutation questions, appending db.<collection>.find() displays the updated collection so tests pass!
SOLUTIONS = {
    "Mongo Lookup": """db.users.aggregate([
  {
    $lookup: {
      from: "departments",
      localField: "department_id",
      foreignField: "_id",
      as: "department_info"
    }
  },
  {
    $unwind: "$department_info"
  },
  {
    $project: {
      _id: 1,
      name: 1,
      department_name: "$department_info.name"
    }
  }
])""",
    "Department-Wise Salary Insights with Employee Count & Filtering": """db.employees.aggregate([
  {
    $group: {
      _id: "$department",
      totalSalary: { $sum: "$salary" },
      averageSalary: { $avg: "$salary" },
      employeeCount: { $sum: 1 }
    }
  },
  {
    $project: {
      _id: 0,
      department: "$_id",
      totalSalary: 1,
      averageSalary: { $round: ["$averageSalary", 2] },
      employeeCount: 1
    }
  },
  {
    $match: {
      totalSalary: { $gt: 300000 }
    }
  },
  {
    $sort: { totalSalary: -1 }
  }
])""",
    "Mongo Lookup with 3 Tables": """db.employees.aggregate([
  {
    $lookup: {
      from: "departments",
      localField: "department_id",
      foreignField: "_id",
      as: "dept"
    }
  },
  {
    $unwind: "$dept"
  },
  {
    $lookup: {
      from: "projects",
      localField: "project_id",
      foreignField: "_id",
      as: "proj"
    }
  },
  {
    $unwind: "$proj"
  },
  {
    $project: {
      _id: 1,
      name: 1,
      department_name: "$dept.name",
      project_name: "$proj.name"
    }
  }
])""",
    "Orders embedding": """db.customers.insertOne({
  name: "John Doe",
  orders: [
    { orderId: 101, amount: 250 },
    { orderId: 102, amount: 450 }
  ]
});
db.customers.find();""",
    "HealthPlus – Patient Records": """db.patients.insertOne({
  patientId: "P101",
  name: "Sarah Lee",
  medicalHistory: [
    { condition: "Hypertension", diagnosedYear: 2018 },
    { condition: "Diabetes", diagnosedYear: 2020 }
  ]
});
db.patients.find();""",
    "GPA and department": """db.students.updateMany(
  { gpa: { $gt: 3.5 } },
  { $set: { honors: true } }
);
db.students.find();""",
    "Increase the age of all students by 1": """db.students.updateMany(
  {},
  { $inc: { age: 1 } }
);
db.students.find();""",
    "Delete an Employee Record": """db.employees.deleteOne({ name: "Apsara" });
db.employees.find();""",
    "Delete many Products": """db.products.deleteMany({ inStock: false });
db.products.find();""",
    "Delete and Update Employees Based on Salary": """db.employees.deleteMany({ salary: { $lt: 30000 } });
db.employees.updateMany({ salary: { $gt: 80000 } }, { $set: { bonus: 5000 } });
db.employees.find();""",
    "Fix Mistaken Student Record": """db.students.updateOne({ roll_no: 12 }, { $set: { roll_no: 15 } });
db.students.find();""",
    "Add Availability Field to All Books": """db.books.updateMany({}, { $set: { available: true } });
db.books.find();""",
    "New Student in SchoolDB": """db.students.insertOne({ name: "Amit", age: 15, grade: "10th" });
db.students.find();""",
    "Add Today’s Dinner Menu to the Dining Hall Collection": """db.dining_hall.insertOne({ meal: "Dinner", items: ["Rice", "Dal", "Paneer"], calories: 650 });
db.dining_hall.find();""",
    "Saturday’s Movie Night to Your Weekend Plans": """db.weekend_plans.insertOne({ activity: "Movie Night", movie: "Inception", time: "8:00 PM" });
db.weekend_plans.find();""",
    "Home Routine": """db.home_routine.insertOne({ task: "Morning Exercise", duration: 30, completed: true });
db.home_routine.find();""",
    "Find Books in MongoDB": """db.books.find({ genre: "Fiction" });""",
    "Learned a New Topic: MongoDB": """db.topics.insertOne({ topic: "MongoDB", status: "Learned" });
db.topics.find();""",
    "MongoDB Insert 103": """db.users.insertOne({ _id: 103, name: "Charlie", age: 28 });
db.users.find();"""
}

with open("unsolved_iwifu91eaccy.json") as f:
    unsolved = json.load(f)

for item in unsolved:
    title = item["q_title"].strip()
    asg_h = item["asg_hash"]
    qh = item["q_hash"]

    # Match solution
    code = None
    for k, v in SOLUTIONS.items():
        if k.lower() == title.lower() or k.lower() in title.lower() or title.lower() in k.lower():
            code = v
            break

    if not code:
        print(f"Skipping (no solution): {title}")
        continue

    # Get details
    detail_url = f"https://my.newtonschool.co/api/v1/course/h/{CID}/assignment/h/{asg_h}/question/h/{qh}/details/"
    req = urllib.request.Request(detail_url, headers={'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'})
    try:
        with urllib.request.urlopen(req) as resp:
            d = json.load(resp)
            pgh = d.get('hash')
            lid = d.get('language_id') or 2003
    except Exception as e:
        print(f"Error getting details for {title}: {e}")
        continue

    # Submit
    submit_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true"
    payload = json.dumps({"source_code": code, "language_id": lid}).encode()
    req_sub = urllib.request.Request(submit_url, data=payload, headers=HEADERS, method="PATCH")
    try:
        with urllib.request.urlopen(req_sub) as resp:
            res = json.load(resp)
            passed = res.get('all_test_case_passed', False)
            print(f"Submitted {title}: all_test_case_passed={passed}")
    except Exception as e:
        print(f"Error submitting {title}: {e}")

    time.sleep(1)

