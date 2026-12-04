import os
import urllib.request, json

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}

with open("unsolved_xvm61g7z7ayt.json") as f:
    unsolved = json.load(f)

for item in unsolved[:10]:
    title = item["q_title"]
    qh = item["q_hash"]
    asg_h = item["asg_hash"]
    url = f"https://my.newtonschool.co/api/v1/course/h/xvm61g7z7ayt/assignment/h/{asg_h}/question/h/{qh}/details/"
    with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
        d = json.load(resp)
        pgh = d.get("hash")
    
    pg_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/"
    with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
        pg = json.load(resp)
        print(f"Title: {title}")
        print(f"  build_status: {pg.get('build_status')}")
        print(f"  test_cases_passed: {pg.get('assignment_course_user_question_mapping', {}).get('all_test_case_passed')}")
        print(f"  earned_points: {pg.get('assignment_course_user_question_mapping', {}).get('earned_points')}")
        print(f"  error: {pg.get('error')}")

