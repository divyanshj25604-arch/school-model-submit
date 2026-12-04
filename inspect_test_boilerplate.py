import os
import urllib.request, json, urllib.parse

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

pgh = "ez6ysr5i64ef"
pg_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/"
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    print("test_boilerplate:", pg.get("test_boilerplate"))
    print("newton_box_json:", pg.get("newton_box_json"))
    print("boilerplate:", pg.get("boilerplate"))

