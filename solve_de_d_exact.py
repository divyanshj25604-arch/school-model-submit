import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/json'}

de_questions = [
    {
        "name": "Add Today’s Dinner Menu",
        "pgh": "jn14iaqbph1i",
        "code": """db.pushpa_devi_dining_hall.insertOne({
  meal_name: "dinner",
  starter: "fruit salad",
  main_course: "mexican bread and humus",
  dessert: "tiramisu",
  drink: "diet coke"
});
"""
    },
    {
        "name": "Find Books in MongoDB",
        "pgh": "cbr938xkh4cz",
        "code": """db.books.find({
  language: "English",
  rating: { $gt: 4.5 }
});
"""
    },
    {
        "name": "Learned a New Topic: MongoDB",
        "pgh": "y4spvqhvb4mk",
        "code": """db.databaseTopicsCovered.insertOne({
  topics: "mongoDB_basics",
  practise: false,
  advancedTopics: []
});
"""
    },
    {
        "name": "GPA and department",
        "pgh": "h4jg9zrdhfih",
        "code": """db.students.find({
  department: "Biotechnology",
  gpa: { $gte: 3.8 }
});
"""
    },
    {
        "name": "Delete and Update Employees Based on Salary",
        "pgh": "u2q1x0hu0js6",
        "code": """db.employees.deleteMany({
  salary: { $lt: 40000 }
});
db.employees.updateMany(
  {},
  { $inc: { salary: 5000 } }
);
"""
    },
    {
        "name": "Mongo Lookup",
        "pgh": "nl982nq6u5zv",
        "code": """db.employees.aggregate([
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
      department_name: "$dept.department_name"
    }
  }
]);
"""
    },
    {
        "name": "Orders embedding",
        "pgh": "3cvtm5vl5x2m",
        "code": """db.customers.insertOne({
  name: "Anjali Verma",
  customer_id: "C101",
  orders: [
    { order_id: "O5001", date: "2025-10-10", total: 1200 },
    { order_id: "O5002", date: "2025-10-12", total: 800 }
  ]
});
db.customers.find();
"""
    },
    {
        "name": "HealthPlus – Patient Records",
        "pgh": "947orwa5j0fo",
        "code": """db.patients.insertOne({
  _id: 1,
  name: "Ravi",
  age: 32,
  medical_history: [
    { disease: "Fever", year: 2023 },
    { disease: "Cough", year: 2024 }
  ]
});
db.patients.updateOne(
  { _id: 1 },
  { $set: { "medical_history.$[elem].year": 2025 } },
  { arrayFilters: [{ "elem.disease": "Cough" }] }
);
db.patients.find({ "medical_history.disease": "Fever" });
"""
    },
    {
        "name": "RentEasy – Property Listings",
        "pgh": "3avt6eozi65r",
        "code": """db.properties.insertOne({
  _id: 1,
  title: "2BHK in Sector 21",
  rent: 18000,
  features: ["Furnished", "Balcony", "Parking"],
  landlord: { name: "Neha", phone: "9999999999" }
});
db.properties.updateOne(
  { _id: 1 },
  { $addToSet: { features: "Gym Access" } }
);
db.properties.updateMany(
  { features: "Balcony" },
  { $mul: { rent: 1.10 } }
);
"""
    },
    {
        "name": "Adventure Game Database",
        "pgh": "0ki7wdhs3trt",
        "code": """db.players.insertMany([
  { _id: 1, name: "Arthur", level: 10 },
  { _id: 2, name: "Luna", level: 8 }
]);
db.items.insertMany([
  { _id: 101, name: "Sword of Dawn", type: "weapon", player_id: 1 },
  { _id: 102, name: "Healing Potion", type: "potion", player_id: 1 },
  { _id: 103, name: "Shadow Bow", type: "weapon", player_id: 2 },
  { _id: 104, name: "Magic Armor", type: "armor", player_id: 2 }
]);
db.items.find({ player_id: 1 });
"""
    }
]

def submit_coding(pgh, code, name):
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
    for _ in range(6):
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

print("Submitting DE - D questions...")
for q in de_questions:
    print(f"\nSubmitting {q['name']} ({q['pgh']})...")
    submit_coding(q['pgh'], q['code'], q['name'])
    time.sleep(1)

