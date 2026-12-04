import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

req = urllib.request.Request('https://my.newtonschool.co/api/v1/user/me/info/?frontend_timestamp=1795521034948', headers=HEADERS)
with urllib.request.urlopen(req) as resp:
    data = json.load(resp)
    print("User Me Info keys:", list(data.keys()))
    for k, v in data.items():
        if isinstance(v, (dict, list)):
            print(f"  {k}:", str(v)[:300])
        else:
            print(f"  {k}: {v}")
