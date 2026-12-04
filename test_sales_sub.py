import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0", "Content-Type": "application/json"}

pgh = "sznijguhngu6"
code = """db.sales.aggregate([
  {
    $group: {
      _id: "$category",
      totalRevenue: {
        $sum: { $multiply: ["$quantity", "$price"] }
      }
    }
  },
  {
    $project: {
      _id: 0,
      category: "$_id",
      totalRevenue: 1
    }
  },
  {
    $sort: {
      category: 1
    }
  }
]);"""

url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true"
payload = json.dumps({"source_code": code, "language_id": 2003}).encode()
req = urllib.request.Request(url, headers=HEADERS, data=payload, method="PATCH")
with urllib.request.urlopen(req) as resp:
    print("Submit status:", resp.status)

sub_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/latest_submission/?username=yrb1907"
for _ in range(8):
    time.sleep(2)
    with urllib.request.urlopen(urllib.request.Request(sub_url, headers=HEADERS)) as resp:
        res = json.load(resp)
        mapping = res.get("submission_test_case_mappings", [{}])[0]
        st = mapping.get("status")
        st_text = mapping.get("status_text")
        print(f"Status: {st} ({st_text}), wrong: {res.get('wrong_submission')}")
        if st not in [2, 5]:
            break
