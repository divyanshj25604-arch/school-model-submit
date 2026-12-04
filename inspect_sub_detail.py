import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

for pgh in ['kyn88w8iknk2', 'i9b4cciw57j6', 'zcilp8oyglmd']:
    sub_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/latest_submission/?username=vanshikarajoria14'
    req_s = urllib.request.Request(sub_url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req_s) as resp:
            sub = json.load(resp)
            print(f"=== {pgh} latest submission ===")
            print("Status:", sub.get('build_status_text'))
            print("Passing:", sub.get('number_of_test_cases_passing'), "/", sub.get('total_test_cases'))
            print("Output:\n", sub.get('build_output')[:600] if sub.get('build_output') else "None")
    except Exception as e:
        print(f"Error {pgh}: {e}")
