import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pgh = 'ofe8w4vejacm'
sub_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/latest_submission/?username=sikunjyadav"
req_s = urllib.request.Request(sub_url, headers=HEADERS)
with urllib.request.urlopen(req_s) as resp:
    d = json.load(resp)
    print(json.dumps(d, indent=2))
