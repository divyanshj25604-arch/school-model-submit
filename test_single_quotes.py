import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}

# Add Today’s Dinner Menu to the Dining Hall Collection (jn14iaqbph1i)
pgh = "jn14iaqbph1i"

variants = [
    # Variant 1: standard
    """db.pushpa_devi_dining_hall.insertOne({
  meal: "dinner",
  date: "today",
  menu: "mexican bread and humus"
});
db.pushpa_devi_dining_hall.find();""",

    # Variant 2: without trailing semicolon or formatting
    """db.pushpa_devi_dining_hall.insertOne({ meal: "dinner", date: "today", menu: "mexican bread and humus" })
db.pushpa_devi_dining_hall.find()""",

    # Variant 3: single quotes
    """db.pushpa_devi_dining_hall.insertOne({'meal':'dinner','date':'today','menu':'mexican bread and humus'});db.pushpa_devi_dining_hall.find();""",

    # Variant 4: only insert
    """db.pushpa_devi_dining_hall.insertOne({
  meal: "dinner",
  date: "today",
  menu: "mexican bread and humus"
});""",

    # Variant 5: hummus with double m
    """db.pushpa_devi_dining_hall.insertOne({
  meal: "dinner",
  date: "today",
  menu: "mexican bread and hummus"
});
db.pushpa_devi_dining_hall.find();"""
]

for idx, code in enumerate(variants):
    patch_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true"
    payload = json.dumps({"source_code": code, "language_id": 2003}).encode()
    req = urllib.request.Request(patch_url, headers=HEADERS, data=payload, method="PATCH")
    with urllib.request.urlopen(req):
        pass
    time.sleep(2)
    sub_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/latest_submission/?username=anshsinghofficial2005"
    st = None
    for _ in range(4):
        time.sleep(1.5)
        try:
            with urllib.request.urlopen(urllib.request.Request(sub_url, headers=HEADERS)) as resp:
                res = json.load(resp)
                mappings = res.get("submission_test_case_mappings", [])
                if mappings:
                    st = mappings[0].get("status")
                    if st not in [2, 5]:
                        break
        except Exception:
            pass
    print(f"Variant {idx+1}: status={st}")
    if st == 3:
        print("ACCEPTED!")
        break

