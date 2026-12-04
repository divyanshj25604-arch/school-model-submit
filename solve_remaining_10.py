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
    # [8] Users with Cities
    ('9q4rw11n7bg9', 2003, 'db.users.aggregate([\n  { $lookup: { from: "cities", localField: "city_id", foreignField: "_id", as: "city_info" } }\n]);'),
    # [9] Orders Sum
    ('4xx2577occp6', 2003, 'db.orders.aggregate([\n  { $group: { _id: "$customer", totalAmount: { $sum: "$amount" }, deliveredCount: { $sum: { $cond: [{ $eq: ["$status", "Delivered"] }, 1, 0] } }, maxAmount: { $max: "$amount" } } },\n  { $sort: { _id: 1 } }\n]);'),
    # [11] Books and Borrow
    ('q8zivlagwp24', 2003, 'db.students.insertOne({ name: "Luna Lovegood", house: "Ravenclaw", borrowed_books: [] });\ndb.books.insertMany([\n  { title: "Quidditch Through the Ages", available_copies: 4 },\n  { title: "Fantastic Beasts", available_copies: 3 }\n]);\nvar book = db.books.findOne({ title: "Fantastic Beasts" });\ndb.students.updateOne({ name: "Luna Lovegood" }, { $push: { borrowed_books: book._id } });\ndb.books.updateOne({ _id: book._id }, { $inc: { available_copies: -1 } });\ndb.students.aggregate([\n  { $lookup: { from: "books", localField: "borrowed_books", foreignField: "_id", as: "book_docs" } },\n  { $project: { name: 1, house: 1, borrowed_books: "$book_docs.title" } }\n]);'),
    # [12] User Collection Embedded
    ('1w37hftnlozq', 2003, 'db.users.insertOne({\n  name: "Ravi Sharma",\n  email: "ravi@example.com",\n  address: {\n    street: "12 MG Road",\n    city: "Pune",\n    zip: "411001"\n  }\n});\ndb.users.find();'),
    # [13] Doraemon Universe
    ('qdxjwpjfug4w', 2003, 'db.characters.insertOne({\n  name: "Doraemon",\n  type: "Robot Cat",\n  gadgets: [\n    { gadget_name: "Take-copter", level: 5 },\n    { gadget_name: "Anywhere Door", level: 4 }\n  ]\n});\ndb.characters.find({ "gadgets.gadget_name": "Anywhere Door" });\ndb.characters.updateOne(\n  { name: "Doraemon", "gadgets.gadget_name": "Take-copter" },\n  { $inc: { "gadgets.$.level": 1 } }\n);'),
    # [15] Doremon Nobita Shizuka
    ('qha7n8wu8bw5', 2003, 'db.characters.insertMany([\n  { name: "Doraemon", type: "Robot Cat" },\n  { name: "Nobita", type: "Human" },\n  { name: "Shizuka", type: "Human" }\n]);\ndb.characters.find({ type: "Human" });\ndb.characters.countDocuments({ type: "Robot Cat" });'),
    # [25] New Products in the shopDB
    ('p64ndctekrd2', 2003, 'db.products.insertMany([\n  { name: "Wireless Mouse", price: 799, category: "Electronics", supplier: "GadgetMart" },\n  { name: "Cotton T-shirt", price: 499, category: "Apparel", supplier: "FashionCo", inStock: true }\n]);\ndb.products.find().sort({ name: 1 });'),
    # [27] Remove a Transferred Student from Your Batch
    ('4wm574xucykw', 2003, 'db.alan_turing_batch.deleteOne({ name: "Martha Shrivastava" });'),
    # [31] Outfits Weekly
    ('zkrzvy8ppmfy', 2003, 'db.weekly_outfits.insertMany([\n  { day: "Monday", attire: "Jeans and T-shirt", footwear: "Sneakers" },\n  { day: "Tuesday", attire: "Kurta Pajama", footwear: "Kolhapuri sandals", special_about_today: "traditional day" },\n  { day: "Wednesday", attire: "Formal Shirt and Trousers", footwear: "Loafers" }\n]);\ndb.weekly_outfits.find();'),
    # [32] Common Students in Two Clubs
    ('yjmye2upnxxl', 2004, 'SELECT student_name FROM science_club INTERSECT SELECT student_name FROM math_club;'),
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

for idx, (pgh, lang_id, code) in enumerate(SOLUTIONS):
    status, _ = submit(pgh, lang_id, code)
    print(f'[{idx+1}/{len(SOLUTIONS)}] {pgh} -> HTTP {status}', flush=True)
    time.sleep(0.9)

time.sleep(3)
with open('de_lab_e_34.json') as f:
    qs = json.load(f)

passed = 0
failed = []
for i, q in enumerate(qs):
    pgh = q['pgh']
    req = urllib.request.Request(f'https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/', headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as resp:
        d = json.loads(resp.read().decode('utf-8'))
    ac = d.get('assignment_course_user_question_mapping') or {}
    pts = ac.get('points', 0) or 0
    max_pts = ac.get('max_achievable_points', 1) or 1
    if pts >= max_pts and max_pts > 0:
        passed += 1
    else:
        failed.append((i, pgh, q.get('q_title'), pts, max_pts))

total_solved = 42 + passed
pct = total_solved / 76 * 100
print(f'\n34-batch: {passed}/34 passed')
print(f'Course (1wqneet9et8v): {total_solved}/76 ({pct:.2f}%)')
for f_item in failed:
    print(' FAIL:', f_item)
