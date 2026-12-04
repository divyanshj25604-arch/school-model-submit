import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/json'}

tests = [
    {
        "name": "CLI Calculator",
        "pgh": "k5y5oi4v8nxk",
        "code": """  const args = process.argv.slice(2);
  const command = args[0];
  const num1 = Number(args[1]);
  const num2 = Number(args[2]);

  let result;
  if (command === 'add') {
    result = num1 + num2;
  } else if (command === 'subtract') {
    result = num1 - num2;
  } else if (command === 'multiply') {
    result = num1 * num2;
  } else if (command === 'divide') {
    result = num1 / num2;
  }
  console.log(result);
"""
    },
    {
        "name": "Add two numbers",
        "pgh": "hjwh7fhwynb9",
        "code": """  const args = process.argv.slice(2);
  const num1 = Number(args[0]);
  const num2 = Number(args[1]);
  console.log(num1 + num2);
"""
    }
]

for t in tests:
    pgh = t["pgh"]
    name = t["name"]
    code = t["code"]
    print(f"\nSubmitting {name} ({pgh})...")
    sub_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true"
    payload = json.dumps({"source_code": code, "language_id": 1999}).encode()
    req = urllib.request.Request(sub_url, data=payload, headers=HEADERS, method='PATCH')
    with urllib.request.urlopen(req) as resp:
        pass
    time.sleep(2)
    chk_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/latest_submission/?username=anshsinghofficial2005"
    with urllib.request.urlopen(urllib.request.Request(chk_url, headers=HEADERS)) as resp:
        res = json.load(resp)
        print(f"{name} result: status={res.get('current_status')}, pass={res.get('number_of_test_cases_passing')}")
