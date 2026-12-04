import os
import urllib.request, json

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}

pgh = "oj9owbt4kiok"
url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/submit/"

# Check what submit endpoint expects by inspecting the 400 error body
req = urllib.request.Request(url, data=b'{}', headers=HEADERS, method="POST")
try:
    urllib.request.urlopen(req)
except urllib.error.HTTPError as e:
    print("Code:", e.code)
    print("Error Body:", e.read().decode())

