import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}
sub_url = "https://my.newtonschool.co/api/v1/playground/coding/h/9djl86fy2ey9/latest_submission/?username=anshsinghofficial2005"
with urllib.request.urlopen(urllib.request.Request(sub_url, headers=HEADERS)) as resp:
    res = json.load(resp)
    print("Latest sub for 9djl86fy2ey9:", res)

