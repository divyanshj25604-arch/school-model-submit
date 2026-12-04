import os
import urllib.request, json, urllib.parse

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

# Let's inspect test output in wmjj73hcf3lu vs ez6ysr5i64ef
for name, pgh in [("Create the Devices Router (PASSED)", "wmjj73hcf3lu"), ("Three-Strike (FAILED)", "ez6ysr5i64ef")]:
    pg_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/"
    with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
        pg = json.load(resp)
        print(f"=== {name} ===")
        print("all_test_case_passed:", pg.get("assignment_course_user_question_mapping", {}).get("all_test_case_passed"))
        print("max_test_case_passed:", pg.get("assignment_course_user_question_mapping", {}).get("max_test_case_passed"))
        print("build_status:", pg.get("build_status"))
        print("testcase_output:", pg.get("testcase_output"))
        print("last_saved_at:", pg.get("last_saved_at"))
        
        # Check files in gitlab
        gl_id = pg.get("git_lab_project_id")
        gl_token = pg.get("access_token")
        tree_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/tree?recursive=true"
        with urllib.request.urlopen(urllib.request.Request(tree_url, headers={'PRIVATE-TOKEN': gl_token})) as t_resp:
            print("Files:", [f['path'] for f in json.load(t_resp)])

