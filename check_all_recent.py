import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

for pgh in ['901aqv6rw5p7', '0jlw5k94928n', 'wachdekia4k0', 'a0mcu5y5tmtn']:
    sub_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/latest_submission/?username=vanshikarajoria14'
    req_s = urllib.request.Request(sub_url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req_s) as resp:
            sub = json.load(resp)
            print(f"{pgh}: status={sub.get('build_status_text')}, passing={sub.get('number_of_test_cases_passing')}/{sub.get('total_test_cases')}")
    except Exception as e:
        print(f"{pgh} error: {e}")
