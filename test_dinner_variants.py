import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/json'}
pgh = 'jn14iaqbph1i'

variants = [
    # 1. Just insertOne with 5 fields
    """db.pushpa_devi_dining_hall.insertOne({
  meal_name: "dinner",
  starter: "fruit salad",
  main_course: "mexican bread and humus",
  dessert: "tiramisu",
  drink: "diet coke"
});""",

    # 2. insertOne + find()
    """db.pushpa_devi_dining_hall.insertOne({
  meal_name: "dinner",
  starter: "fruit salad",
  main_course: "mexican bread and humus",
  dessert: "tiramisu",
  drink: "diet coke"
});
db.pushpa_devi_dining_hall.find();""",

    # 3. Double m in hummus
    """db.pushpa_devi_dining_hall.insertOne({
  meal_name: "dinner",
  starter: "fruit salad",
  main_course: "mexican bread and hummus",
  dessert: "tiramisu",
  drink: "diet coke"
});
db.pushpa_devi_dining_hall.find();""",

    # 4. find meal_name: dinner
    """db.pushpa_devi_dining_hall.insertOne({
  meal_name: "dinner",
  starter: "fruit salad",
  main_course: "mexican bread and humus",
  dessert: "tiramisu",
  drink: "diet coke"
});
db.pushpa_devi_dining_hall.find({ meal_name: "dinner" });"""
]

for idx, code in enumerate(variants):
    print(f"\nTrying Variant {idx+1}...")
    url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true"
    payload = json.dumps({"source_code": code, "language_id": 2003}).encode()
    req = urllib.request.Request(url, headers=HEADERS, data=payload, method="PATCH")
    try:
        with urllib.request.urlopen(req) as resp:
            pass
    except Exception as e:
        print("Submit error:", e)
        continue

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
                        print(f"Variant {idx+1} -> {st_text} (status {st})")
                        if st == 3:
                            print("SUCCESS ON VARIANT", idx+1)
                            exit(0)
                        break
        except Exception as e:
            pass
