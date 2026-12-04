import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}
CID = "iwifu91eaccy"

with open(f"unsolved_{CID}.json") as f:
    unsolved = json.load(f)

for u in unsolved:
    title = u['q_title'].strip()
    asg_h = u['asg_hash']
    qh = u['q_hash']

    # Get assignment question details from question API
    q_url = f"https://my.newtonschool.co/api/v1/course/h/{CID}/assignment/h/{asg_h}/question/h/{qh}/details/"
    with urllib.request.urlopen(urllib.request.Request(q_url, headers=HEADERS)) as resp:
        d = json.load(resp)
        pgh = d.get("hash")
    
    # get question text from assignment-question endpoint
    aq_url = f"https://my.newtonschool.co/api/v1/assignment-question/h/{qh}/"
    try:
        with urllib.request.urlopen(urllib.request.Request(aq_url, headers=HEADERS)) as resp:
            aq = json.load(resp)
            print(f"=== {title} ({qh}) ===")
            print(aq.get("body", "")[:400])
            print("--- Sample test cases ---")
            for tc in aq.get("test_cases", [])[:2]:
                print("Input:", str(tc.get("input"))[:100], "Output:", str(tc.get("output"))[:100])
    except Exception as e:
        # Try from playground
        pg_url = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/"
        try:
            with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
                pg = json.load(resp)
                print(f"=== {title} ({pgh}) [from pg] ===")
                print(pg.get("description", "")[:400])
        except Exception as e2:
            print(f"Error {title}: {e2}")

