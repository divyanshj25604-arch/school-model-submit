import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pgh = 'ofe8w4vejacm'
url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/all_submission/"
req = urllib.request.Request(url, headers=HEADERS)
with urllib.request.urlopen(req) as resp:
    subs = json.load(resp)
    print("All subs count:", len(subs))
    if subs:
        print("Sub 0 keys:", list(subs[0].keys()))
        print("Sub 0 source_code:", repr(subs[0].get('source_code')))
