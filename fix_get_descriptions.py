import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}
CID = "iwifu91eaccy"

with open(f"unsolved_{CID}.json") as f:
    unsolved = json.load(f)

for u in unsolved[:5]:
    title = u['q_title'].strip()
    asg_h = u['asg_hash']
    qh = u['q_hash']

    # Let's inspect the assignment question endpoint
    url = f"https://my.newtonschool.co/api/v1/course/h/{CID}/assignment/h/{asg_h}/question/h/{qh}/"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
            data = json.load(resp)
            print(f"=== {title} ({qh}) ===")
            print("Keys:", data.keys())
            if "question" in data:
                q_data = data["question"]
                print("Question title:", q_data.get("title"))
                print("Question body:", q_data.get("body", "")[:300])
            elif "body" in data:
                print("Body:", data.get("body", "")[:300])
    except Exception as e:
        print(f"Error {title}: {e}")

