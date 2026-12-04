import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

for pgh in ['wachdekia4k0', '901aqv6rw5p7', '0jlw5k94928n', '0e3ggtef7kit']:
    sub_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/latest_submission/?username=vanshikarajoria14'
    req_s = urllib.request.Request(sub_url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req_s) as resp:
            sub = json.load(resp)
            print(f"=== {pgh} ===")
            print("Status:", sub.get('build_status_text'), sub.get('status'))
            print("Keys:", list(sub.keys()))
            for k in ['build_output', 'error', 'message', 'data', 'details', 'testcases']:
                if sub.get(k):
                    print(f"  {k}:", str(sub.get(k))[:300])
    except Exception as e:
        print(f"Error {pgh}: {e}")
