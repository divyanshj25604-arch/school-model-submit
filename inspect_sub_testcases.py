import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

for pgh in ['901aqv6rw5p7', 'wachdekia4k0']:
    sub_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/latest_submission/?username=vanshikarajoria14'
    req_s = urllib.request.Request(sub_url, headers=HEADERS)
    with urllib.request.urlopen(req_s) as resp:
        sub = json.load(resp)
        print(f"=== {pgh} ===")
        print("submission_error:", sub.get('submission_error'))
        test_cases = sub.get('test_cases')
        if test_cases:
            print("Number of testcases:", len(test_cases))
            for tc in test_cases:
                print("  TC:", tc)
