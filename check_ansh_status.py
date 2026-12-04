import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

courses = [
    ("AP - D", "clbqs5nn2v57"),
    ("AP Lab 2 - D", "xvm61g7z7ayt"),
    ("DE - D", "iwifu91eaccy"),
    ("DE Lab 2 - D", "03tas891y9kp")
]

summary = {}
for name, cid in courses:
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

    pct = (sol / tot * 100) if tot else 0
    target_90 = int(tot * 0.90) + (1 if (tot * 0.90) % 1 > 0 else 0)
    needed = max(0, target_90 - sol)
    summary[name] = {"cid": cid, "sol": sol, "tot": tot, "pct": pct, "target_90": target_90, "needed": needed}
    print(f"{name} ({cid}): {sol}/{tot} ({pct:.2f}%) | Target 90%: {target_90}/{tot} (Need {needed} more)")
    with open(f"unsolved_{cid}.json", "w") as f:
        json.dump(unsolved, f, indent=2)

with open("ansh_status_summary.json", "w") as f:
    json.dump(summary, f, indent=2)
