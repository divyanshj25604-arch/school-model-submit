import os
import urllib.request, json

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}

with open("unsolved_iwifu91eaccy.json") as f:
    unsolved = json.load(f)

for item in unsolved:
    asg_h = item["asg_hash"]
    qh = item["q_hash"]
    title = item["q_title"]
    url = f"https://my.newtonschool.co/api/v1/course/h/iwifu91eaccy/assignment/h/{asg_h}/question/h/{qh}/details/"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
            d = json.load(resp)
            pgh = d.get("hash")
            pg_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/"
            with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as pg_resp:
                pg = json.load(pg_resp)
                map_info = pg.get("assignment_course_user_question_mapping", {})
                passed = map_info.get("all_test_case_passed")
                score = map_info.get("earned_points")
                print(f"{title}: passed={passed}, score={score}, source={bool(pg.get('source_code'))}")
    except Exception as e:
        print(f"Error {title}: {e}")

