import os
import urllib.request, json, urllib.parse

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

# Check schema.prisma in vjas4wlld73z, zfruy4n9o05i, o8hbwuysht5y
pghs = [
    ("Build a WebSeries Table", "vjas4wlld73z"),
    ("Create a Prisma User Model for WebSeries", "zfruy4n9o05i"),
    ("Create Product Inventory Model", "o8hbwuysht5y")
]

for name, pgh in pghs:
    url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/"
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
        pg = json.load(resp)
        map_info = pg.get("assignment_course_user_question_mapping", {})
        print(f"=== {name} ({pgh}) ===")
        print("all_test_case_passed:", map_info.get("all_test_case_passed"))
        gl_id = pg.get("git_lab_project_id")
        gl_token = pg.get("access_token")

    f_url = f"https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/files/{urllib.parse.quote('schema.prisma', safe='')}/raw?ref=main"
    try:
        with urllib.request.urlopen(urllib.request.Request(f_url, headers={'PRIVATE-TOKEN': gl_token})) as resp:
            print("schema.prisma:\n", resp.read().decode())
    except Exception as e:
        print("Error reading schema.prisma:", e)

