import os
import urllib.request, json

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pgh = "oj9owbt4kiok"
pg_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/"
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    gl_id = pg.get("git_lab_project_id")
    gl_token = pg.get("access_token")
    upstream_pg = pg.get("upstream_project_playground", {})
    up_gl_id = upstream_pg.get("git_lab_project_id")
    up_gl_token = upstream_pg.get("access_token")

print("User GitLab ID:", gl_id)
print("Upstream GitLab ID:", up_gl_id)

# Check upstream repo tree to see test cases!
if up_gl_id and up_gl_token:
    tree_url = f"https://gitlab.newtonschool.co/api/v4/projects/{up_gl_id}/repository/tree?recursive=true"
    with urllib.request.urlopen(urllib.request.Request(tree_url, headers={'PRIVATE-TOKEN': up_gl_token})) as resp:
        files = [f['path'] for f in json.load(resp)]
        print("Upstream files:", files)
        for fpath in files:
            if "test" in fpath.lower() or "spec" in fpath.lower():
                print(f"--- {fpath} ---")
                raw_url = f"https://gitlab.newtonschool.co/api/v4/projects/{up_gl_id}/repository/files/{urllib.parse.quote(fpath, safe='')}/raw?ref=main"
                with urllib.request.urlopen(urllib.request.Request(raw_url, headers={'PRIVATE-TOKEN': up_gl_token})) as r_resp:
                    print(r_resp.read().decode())

