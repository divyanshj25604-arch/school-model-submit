import os
import urllib.request, json, time, re, importlib.util

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/json'}
CID = 'b2dw0kdg00ss'

def norm(t):
    t = re.sub(r'^\[Day\s*\d+\]\s*', '', t, flags=re.IGNORECASE).strip().lower()
    return t

# Build title -> (lang_id, code) map
sol_map = {}

def load_sols(path):
    spec = importlib.util.spec_from_file_location("m", path)
    mod = importlib.util.module_from_spec(spec)
    # prevent execution of top-level loop by reading SOLS via ast or just parsing
    with open(path) as f:
        src = f.read()
    # extract SOLS list safely
    ns = {}
    idx = src.find("\nfor pgh,")
    if idx != -1:
        src = src[:idx]
    exec(src, ns)
    for pgh, lang_id, title, code in ns['SOLS']:
        sol_map[norm(title)] = (lang_id, code)

for p in ['solve_de_endsem_b1.py', 'solve_de_endsem_b2.py', 'solve_de_endsem_b3.py', 'solve_de_endsem_b4.py']:
    load_sols(p)

# Add Cancellation rate by city
sol_map[norm('Cancellation rate by city')] = (2004, """SELECT city,
       COUNT(*) AS total_rides,
       SUM(CASE WHEN status = 'Cancelled' THEN 1 ELSE 0 END) AS cancelled,
       ROUND(100.0 * SUM(CASE WHEN status = 'Cancelled' THEN 1 ELSE 0 END) / COUNT(*), 1) AS cancel_pct
FROM rides
GROUP BY city
ORDER BY cancel_pct DESC, city ASC;""")

# Add short title aliases where b1..b4 had shortened titles
sol_map[norm('Tips and clean-up in the rides table')] = sol_map[norm('Tips and clean-up in rides')]
sol_map[norm('MongoDB collection customerRecord')] = sol_map[norm('customerRecord')]
sol_map[norm('Department-Wise Salary Insights with Employee Count & Filtering')] = sol_map[norm('Department-Wise Salary Insights')]

# Load solve_de_d.py MongoDB solutions
with open('solve_de_d.py') as f:
    src = f.read()
idx_end = src.find("\ndef ")
if idx_end == -1:
    idx_end = src.find("\nfor ")
ns = {}
exec(src[:idx_end], ns)
for k, v in ns.get('SOLUTIONS', {}).items():
    if norm(k) not in sol_map:
        sol_map[norm(k)] = (2003, v)

# Extra MongoDB fixes from solve_de_d_exact.py
sol_map[norm('HealthPlus – Patient Records')] = (2003, """db.patients.insertOne({
  _id: 1, name: "Ravi", age: 32,
  medical_history: [{ disease: "Fever", year: 2023 }, { disease: "Cough", year: 2024 }]
});
db.patients.updateOne({ _id: 1 }, { $set: { "medical_history.$[elem].year": 2025 } }, { arrayFilters: [{ "elem.disease": "Cough" }] });
db.patients.find({ "medical_history.disease": "Fever" });""")

sol_map[norm('RentEasy – Property Listings')] = (2003, """db.properties.insertOne({
  _id: 1, title: "2BHK in Sector 21", rent: 18000,
  features: ["Furnished", "Balcony", "Parking"],
  landlord: { name: "Neha", phone: "9999999999" }
});
db.properties.updateOne({ _id: 1 }, { $addToSet: { features: "Gym Access" } });
db.properties.updateMany({ features: "Balcony" }, { $mul: { rent: 1.10 } });""")

sol_map[norm('Adventure Game Database')] = (2003, """db.players.insertMany([{ _id: 1, name: "Arthur", level: 10 }, { _id: 2, name: "Luna", level: 8 }]);
db.items.insertMany([
  { _id: 101, name: "Sword of Dawn", type: "weapon", player_id: 1 },
  { _id: 102, name: "Healing Potion", type: "potion", player_id: 1 },
  { _id: 103, name: "Shadow Bow", type: "weapon", player_id: 2 },
  { _id: 104, name: "Magic Armor", type: "armor", player_id: 2 }
]);
db.items.find({ player_id: 1 });""")

sol_map[norm('Orders embedding')] = (2003, """db.customers.insertOne({
  name: "John Doe",
  email: "john@example.com",
  orders: [
    { order_id: "O5001", date: "2025-10-10", total: 1200 },
    { order_id: "O5002", date: "2025-10-12", total: 800 }
  ]
});
db.customers.find();""")

with open('unsolved_b2dw0kdg00ss.json') as f:
    items = json.load(f)

print(f'Loaded {len(sol_map)} solutions. Processing {len(items)} unsolved items...')

submitted = 0
missing = []
for idx, it in enumerate(items):
    key = norm(it['q_title'])
    if key not in sol_map:
        missing.append(it['q_title'])
        continue
    lang_id, code = sol_map[key]
    det_url = f"https://my.newtonschool.co/api/v1/course/h/{CID}/assignment/h/{it['asg_hash']}/question/h/{it['q_hash']}/details/"
    pgh = None
    for _ in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(det_url, headers=HEADERS)) as resp:
                pgh = json.load(resp).get('hash')
                break
        except Exception as e:
            if '429' in str(e):
                time.sleep(3)
            else:
                break
    if not pgh:
        continue
    sub_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true"
    for _ in range(3):
        try:
            req = urllib.request.Request(sub_url, headers=HEADERS, data=json.dumps({'source_code': code, 'language_id': lang_id}).encode(), method='PATCH')
            with urllib.request.urlopen(req) as resp:
                submitted += 1
                break
        except Exception as e:
            if '429' in str(e):
                time.sleep(3)
            else:
                print('ERR', it['q_title'], e)
                break
    time.sleep(0.5)
    if (idx + 1) % 25 == 0:
        print(f'Progress: {idx + 1}/{len(items)} (submitted {submitted})')

print(f'Done submitting {submitted} questions. Missing ({len(missing)}): {missing}')
time.sleep(6)

# Final check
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
