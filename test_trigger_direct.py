import os
import urllib.request, json

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {
    'Authorization': f'Bearer {NS_TOKEN}',
    'Content-Type': 'application/json',
    'User-Agent': 'Mozilla/5.0'
}

pgh = 'vjas4wlld73z'
url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true"
req = urllib.request.Request(url, data=b'{}', headers=HEADERS, method='PATCH')
try:
    with urllib.request.urlopen(req) as resp:
        print("Status:", resp.status)
        d = json.load(resp)
        print("Build status:", d.get('build_status'))
        print("Keys:", list(d.keys())[:10])
except Exception as e:
    print("Error:", e)
