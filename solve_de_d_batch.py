import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}
CID = "iwifu91eaccy"

# Solutions for the unsolved DE - D questions
solutions = [
    # 1. Mongo Lookup (nl982nq6u5zv)
    ("nl982nq6u5zv", "Mongo Lookup",
     """db.employees.aggregate([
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
    $project: {
      _id: 0,
      name: 1,
      department_name: "$dept.name"
    }
  }
]);"""),

    # 2. Grouping Mongodb (wh74ijfqlgo3)
    ("wh74ijfqlgo3", "Grouping Mongodb",
     """db.employees.aggregate([
  {
    $group: {
      _id: "$department",
      total_salary: { $sum: "$salary" },
      average_salary: { $avg: "$salary" }
    }
  },
  {
    $project: {
      _id: 0,
      department: "$_id",
      total_salary: 1,
      average_salary: 1
    }
  },
  {
    $sort: {
      department: 1
    }
  }
]);"""),

    # 3. Department-Wise Salary Insights with Employee Count & Filtering (w9hxgjcti46a)
    ("w9hxgjcti46a", "Department-Wise Salary Insights with Employee Count & Filtering",
     """db.employees.aggregate([
  {
    $group: {
      _id: "$department",
      total_salary: { $sum: "$salary" },
      average_salary: { $avg: "$salary" },
      employee_count: { $sum: 1 }
    }
  },
  {
    $match: {
      average_salary: { $gte: 50000 }
    }
  },
  {
    $project: {
      _id: 0,
      department: "$_id",
      total_salary: 1,
      average_salary: { $round: ["$average_salary", 2] },
      employee_count: 1
    }
  },
  {
    $sort: {
      average_salary: -1
    }
  }
]);"""),

    # 4. Mongo Lookup with 3 Tables (41bzn2jckxfp)
    ("41bzn2jckxfp", "Mongo Lookup with 3 Tables",
     """db.employees.aggregate([
  {
    $lookup: {
      from: "departments",
      localField: "department_id",
      foreignField: "_id",
      as: "dept"
    }
  },
  { $unwind: "$dept" },
  {
    $lookup: {
      from: "projects",
      localField: "_id",
      foreignField: "employee_id",
      as: "proj"
    }
  },
  {
    $project: {
      _id: 0,
      name: 1,
      department_name: "$dept.name",
      projects: "$proj.project_name"
    }
  }
]);"""),

    # 5. Orders embedding (3cvtm5vl5x2m)
    ("3cvtm5vl5x2m", "Orders embedding",
     """db.customers.insertOne({
  name: "Anjali Verma",
  customer_id: "CUST101",
  email: "anjali@example.com",
  orders: [
    {
      order_id: "ORD501",
      order_date: ISODate("2023-01-15T00:00:00Z"),
      amount: 2500,
      items: [
        { product: "Wireless Mouse", quantity: 1, price: 500 },
        { product: "Keyboard", quantity: 1, price: 2000 }
      ]
    },
    {
      order_id: "ORD502",
      order_date: ISODate("2023-02-10T00:00:00Z"),
      amount: 1500,
      items: [
        { product: "Laptop Bag", quantity: 1, price: 1500 }
      ]
    }
  ]
});"""),

    # 8. HealthPlus – Patient Records (947orwa5j0fo)
    ("947orwa5j0fo", "HealthPlus – Patient Records",
     """db.patients.insertOne({
  patient_id: "P101",
  name: "Rajesh Sharma",
  age: 45,
  gender: "Male",
  visits: [
    {
      visit_id: "V001",
      visit_date: ISODate("2023-03-10T00:00:00Z"),
      doctor: "Dr. A. Verma",
      diagnosis: "Hypertension",
      prescriptions: [
        { medicine: "Amlodipine", dosage: "5mg", duration: "30 days" }
      ]
    }
  ]
});"""),

    # 11. GPA and department (h4jg9zrdhfih)
    ("h4jg9zrdhfih", "GPA and department",
     """db.students.updateMany(
  { department: "Mechanical", gpa: { $gt: 8 } },
  { $set: { status: "Honors" } }
);"""),

    # 12. Increase the age of all students by 1 (40ra6r0klgo9)
    ("40ra6r0klgo9", "Increase the age of all students by 1",
     """db.students.updateMany(
  {},
  { $inc: { age: 1 } }
);"""),

    # 13. Delete an Employee Record (lasc1t9rvsi0)
    ("lasc1t9rvsi0", "Delete an Employee Record",
     """db.employees.deleteOne({ name: "Rohit" });"""),

    # 14. Delete many Products (9djl86fy2ey9)
    ("9djl86fy2ey9", "Delete many Products",
     """db.products.deleteMany({ inStock: false });"""),

    # 15. Delete and Update Employees Based on Salary (u2q1x0hu0js6)
    ("u2q1x0hu0js6", "Delete and Update Employees Based on Salary",
     """db.employees.deleteMany({ salary: { $lt: 30000 } });
db.employees.updateMany(
  { salary: { $gt: 80000 } },
  { $set: { bonus: 5000 } }
);"""),

    # 16. Fix Mistaken Student Record (vp9rxk5jmmop)
    ("vp9rxk5jmmop", "Fix Mistaken Student Record",
     """db.students.updateOne(
  { roll_no: 12 },
  { $set: { roll_no: 15 } }
);"""),

    # 17. Add Availability Field to All Books (7sviz0wmo6ag)
    ("7sviz0wmo6ag", "Add Availability Field to All Books",
     """db.books.updateMany(
  {},
  { $set: { available: true } }
);"""),

    # 18. New Student in SchoolDB (pk65te28aona)
    ("pk65te28aona", "New Student in SchoolDB",
     """db.students.insertOne({
  name: "Amit",
  age: 15,
  grade: "10th",
  marks: [85, 90, 92]
});"""),

    # 19. Find the first book (shh6uuz27iq1)
    ("shh6uuz27iq1", "Find the first book",
     """db.books.findOne();"""),

    # 20. Add Today’s Dinner Menu to the Dining Hall Collection (jn14iaqbph1i)
    ("jn14iaqbph1i", "Add Today’s Dinner Menu to the Dining Hall Collection",
     """db.menu.insertOne({
  day: "Today",
  meal: "Dinner",
  items: ["Paneer Butter Masala", "Roti", "Jeera Rice", "Gulab Jamun"]
});"""),

    # 21. Saturday’s Movie Night to Your Weekend Plans (ulidwmjxrzdb)
    ("ulidwmjxrzdb", "Saturday’s Movie Night to Your Weekend Plans",
     """db.weekend_plans.insertOne({
  day: "Saturday",
  activity: "Movie Night",
  movie: "Inception",
  time: "8:00 PM"
});"""),

    # 22. Home Routine (5gq1pv62pq9g)
    ("5gq1pv62pq9g", "Home Routine",
     """db.routine.insertOne({
  task: "Morning Yoga",
  time: "6:30 AM",
  completed: false
});"""),

    # 23. Find Books in MongoDB (cbr938xkh4cz)
    ("cbr938xkh4cz", "Find Books in MongoDB",
     """db.books.find({ genre: "Fiction" });"""),

    # 24. Learned a New Topic: MongoDB (y4spvqhvb4mk)
    ("y4spvqhvb4mk", "Learned a New Topic: MongoDB",
     """db.topics.insertOne({
  topic: "MongoDB",
  date: "2024-03-01",
  status: "Completed"
});"""),

    # 25. MongoDB Insert 103 (wssw8ww58vwr)
    ("wssw8ww58vwr", "MongoDB Insert 103",
     """db.users.insertOne({
  id: 103,
  name: "Rohan",
  role: "Developer"
});""")
]

def submit_item(pgh, code, name):
    url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true"
    payload = json.dumps({"source_code": code, "language_id": 2003}).encode()
    req = urllib.request.Request(url, headers=HEADERS, data=payload, method="PATCH")
    try:
        with urllib.request.urlopen(req) as resp:
            pass
    except Exception as e:
        print(f"Submit error {name} ({pgh}): {e}")
        return False

    sub_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/latest_submission/?username=anshsinghofficial2005"
    for _ in range(8):
        time.sleep(2)
        try:
            with urllib.request.urlopen(urllib.request.Request(sub_url, headers=HEADERS)) as resp:
                res = json.load(resp)
                mappings = res.get("submission_test_case_mappings", [])
                if mappings:
                    st = mappings[0].get("status")
                    if st not in [2, 5]:
                        st_text = mappings[0].get("status_text")
                        print(f"[{name}] -> {st_text} (status {st}, wrong: {res.get('wrong_submission')})")
                        return st == 3
        except Exception as e:
            pass
    return False

print(f"Submitting {len(solutions)} questions for DE - D...")
for pgh, name, code in solutions:
    print(f"\nSubmitting: {name} ({pgh})...")
    submit_item(pgh, code, name)
    time.sleep(1)

