import os
import urllib.request, json
TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}
cid = "b2dw0kdg00ss"

asgs = []
offset = 0
limit = 50
while True:
    url = f"https://my.newtonschool.co/api/v2/course/h/{cid}/assignment/all/?limit={limit}&offset={offset}"
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read().decode())
        results = data.get("results", [])
        asgs.extend(results)
        if not data.get("next"):
            break
        offset += limit

tot = 0
sol = 0
unsolved = []
for a in asgs:
    for q in a.get("assignment_questions", []):
        tot += 1
        is_s = (q.get("attempt_status") == 3) or (q.get("earned_points", 0) >= q.get("earnable_points", 1) and q.get("earnable_points", 1) > 0)
        if is_s:
            sol += 1
        else:
            unsolved.append({
                "asg_hash": a.get("hash"),
                "asg_title": a.get("title"),
                "q_hash": q.get("hash"),
                "q_title": q.get("question_title"),
                "mapping_hash": q.get("assignment_course_user_question_mapping_hash")
            })

print(f"DE - E Solved: {sol}/{tot} ({(sol/tot*100):.2f}%)")
print(f"Need {61-sol} more to reach 61/64 (95.31%)")
print("All unsolved:")
for i, u in enumerate(unsolved):
    asg_h = u['asg_hash']
    qh = u['q_hash']
    asg_t = u['asg_title']
    qt = u['q_title']
    print(f"{i+1}. asg: {asg_h} | q: {qh} | {asg_t} -> {qt}")

with open("unsolved_de.json", "w") as f:
    json.dump(unsolved, f, indent=2)
