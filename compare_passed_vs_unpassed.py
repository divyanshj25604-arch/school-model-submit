import os
import urllib.request, json

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}

# 1. Passed: Build User Authentication APIs - Hashing (iwvqtkdr66g8)
with urllib.request.urlopen(urllib.request.Request("https://my.newtonschool.co/api/v1/playground/project/h/iwvqtkdr66g8/", headers=HEADERS)) as resp:
    passed_pg = json.load(resp)

# 2. Unpassed: oj9owbt4kiok
with urllib.request.urlopen(urllib.request.Request("https://my.newtonschool.co/api/v1/playground/project/h/oj9owbt4kiok/", headers=HEADERS)) as resp:
    unpassed_pg = json.load(resp)

diff_keys = {}
for k in passed_pg:
    if passed_pg.get(k) != unpassed_pg.get(k):
        diff_keys[k] = (str(passed_pg.get(k))[:60], str(unpassed_pg.get(k))[:60])

print("Differences:")
for k, v in diff_keys.items():
    print(f" {k}: {v[0]} vs {v[1]}")

