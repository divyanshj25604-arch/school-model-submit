import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/json'}
pgh = '3avt6eozi65r'

time.sleep(3)

# In HealthPlus (which passed), the pattern was:
# insertOne(...)
# updateOne(...)
# find(...)
code = """db.properties.insertOne({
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
db.properties.find();
"""

url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true"
payload = json.dumps({"source_code": code, "language_id": 2003}).encode()
req = urllib.request.Request(url, headers=HEADERS, data=payload, method="PATCH")
try:
    with urllib.request.urlopen(req) as resp:
        print("Submitted RentEasy!")
except Exception as e:
    print("Submit error:", e)
    exit(1)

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
                    print(f"RentEasy with find() -> {st_text} (status {st})")
                    break
    except Exception as e:
        pass
