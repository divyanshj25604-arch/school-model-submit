import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}
CID = "iwifu91eaccy"

SOLS = {
    # 1. Mongo Lookup
    # Collection: employees and departments (or users and departments)
    "nl982nq6u5zv": """db.users.aggregate([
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
]);""",

    # 2. Department-Wise Salary Insights with Employee Count & Filtering
    "w9hxgjcti46a": """db.employees.aggregate([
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
]);""",

    # 3. Mongo Lookup with 3 Tables
    "41bzn2jckxfp": """db.employees.aggregate([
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
]);""",

    # 4. Mongo Optional
    "bn6micizukcj": """db.courses.aggregate([
  { $match: { course_name: "MongoDB" } },
  {
    $lookup: {
      from: "scores",
      localField: "course_id",
      foreignField: "course_id",
      as: "score_docs"
    }
  },
  { $unwind: "$score_docs" },
  {
    $lookup: {
      from: "students",
      localField: "score_docs.student_id",
      foreignField: "student_id",
      as: "student_docs"
    }
  },
  { $unwind: "$student_docs" },
  {
    $group: {
      _id: "$student_docs.name"
    }
  }
]);""",

    # 5. Fix Mistaken Student Record
    "vp9rxk5jmmop": """var u = db.students.updateOne(
  { name: "Riya", year: 3, department: "Computer Science" },
  { $set: { year: 4 } }
);
db.students.find({ name: "Riya" });""",

    # 6. Add Today’s Dinner Menu to the Dining Hall Collection
    "jn14iaqbph1i": """db.pushpa_devi_dining_hall.insertOne({
  meal: "dinner",
  date: "today",
  menu: "mexican bread and humus"
});
db.pushpa_devi_dining_hall.find();""",

    # 7. Add Availability Field to All Books
    "7sviz0wmo6ag": """db.books.updateMany({}, { $set: { available: true } });"""
}

for pgh, code in SOLS.items():
    patch_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true"
    payload = json.dumps({"source_code": code, "language_id": 2003}).encode()
    try:
        req = urllib.request.Request(patch_url, headers=HEADERS, data=payload, method="PATCH")
        with urllib.request.urlopen(req):
            pass
        print(f"Submitted {pgh}...")
    except Exception as e:
        print(f"Error {pgh}: {e}")

time.sleep(3)

# Check results
for pgh in SOLS.keys():
    sub_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/latest_submission/?username=anshsinghofficial2005"
    for _ in range(5):
        time.sleep(2)
        try:
            with urllib.request.urlopen(urllib.request.Request(sub_url, headers=HEADERS)) as resp:
                res = json.load(resp)
                mappings = res.get("submission_test_case_mappings", [])
                if mappings:
                    st = mappings[0].get("status")
                    if st not in [2, 5]:
                        st_text = mappings[0].get("status_text")
                        print(f"[{pgh}] -> {st_text} (status {st})")
                        break
        except Exception:
            pass

