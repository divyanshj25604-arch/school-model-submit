import os
import urllib.request, json

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

courses = [
    ("DE Lab 1 - B", "bbfp0ruoeruc"),
    ("DE - B", "jdkhmuaug991")
]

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
    print(f"{name} ({cid}): {sol}/{tot} ({pct:.2f}%)")
    target_95 = int(tot * 0.95) + (1 if (tot * 0.95) % 1 > 0 else 0)
    print(f"Target 95%: {target_95}/{tot} (Need to solve {max(0, target_95 - sol)} more)")
    with open(f"unsolved_{cid}.json", "w") as f:
        json.dump(unsolved, f, indent=2)

