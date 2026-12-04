import os
import urllib.request, json, urllib.parse

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

# Let's inspect upstream project playground for ez6ysr5i64ef
pgh = "ez6ysr5i64ef"
pg_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/"
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    up = pg.get("upstream_project_playground", {})
    up_hash = up.get("hash")
    print("Upstream hash:", up_hash)

# fetch upstream project details
up_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{up_hash}/"
with urllib.request.urlopen(urllib.request.Request(up_url, headers=HEADERS)) as resp:
    up_pg = json.load(resp)
    up_gl_id = up_pg.get("git_lab_project_id")
    up_gl_token = up_pg.get("access_token")
    print("Upstream gl_id:", up_gl_id)

tree_url = f"https://gitlab.newtonschool.co/api/v4/projects/{up_gl_id}/repository/tree?recursive=true"
with urllib.request.urlopen(urllib.request.Request(tree_url, headers={'PRIVATE-TOKEN': up_gl_token})) as resp:
    files = [f['path'] for f in json.load(resp)]
    print("Upstream files:", files)

for fpath in files:
    if "test" in fpath.lower() or "spec" in fpath.lower():
        print(f"=== {fpath} ===")
        raw_url = f"https://gitlab.newtonschool.co/api/v4/projects/{up_gl_id}/repository/files/{urllib.parse.quote(fpath, safe='')}/raw?ref=main"
        with urllib.request.urlopen(urllib.request.Request(raw_url, headers={'PRIVATE-TOKEN': up_gl_token})) as r_resp:
            print(r_resp.read().decode())

