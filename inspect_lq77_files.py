import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

# Playground ID from MD: lq77ispsoe8v
pgh = "lq77ispsoe8v"
pg_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/"
with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
    pg = json.load(resp)
    print("User:", pg.get("user", {}).get("username"))
    print("all_test_case_passed:", pg.get("assignment_course_user_question_mapping", {}).get("all_test_case_passed"))
    gl_id = pg.get("git_lab_project_id")
    gl_token = pg.get("access_token")

# Let's inspect gitlab repository of lq77ispsoe8v!
tree_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/tree?recursive=true"
with urllib.request.urlopen(urllib.request.Request(tree_url, headers={'PRIVATE-TOKEN': gl_token})) as resp:
    tree = json.load(resp)
    print("Files in lq77ispsoe8v:")
    for f in tree:
        print(" -", f['path'])

# Fetch src/eventManager.js and src/index.js!
for path in ['src/eventManager.js', 'src/index.js']:
    f_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/files/{urllib.parse.quote(path, safe='')}/raw?ref=main"
    with urllib.request.urlopen(urllib.request.Request(f_url, headers={'PRIVATE-TOKEN': gl_token})) as resp:
        print(f"=== {path} ===")
        print(resp.read().decode())

