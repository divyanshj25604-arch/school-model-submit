import json

with open("past_solutions_extracted.json") as f:
    past_sols = json.load(f)

with open("parsed_md_solutions.json") as f:
    md_sols = json.load(f)

# Combine dictionaries
all_known_sols = {}
all_known_sols.update(past_sols)
all_known_sols.update(md_sols)

courses = [
    ("DE Lab 2 - D", "03tas891y9kp"),
    ("DE - D", "iwifu91eaccy"),
    ("AP Lab 2 - D", "xvm61g7z7ayt"),
    ("AP - D", "clbqs5nn2v57")
]

for name, cid in courses:
    with open(f"unsolved_{cid}.json") as f:
        unsolved = json.load(f)
    matched = []
    unmatched = []
    for u in unsolved:
        t = u['q_title'].strip()
        if t in all_known_sols:
            matched.append(t)
        else:
            unmatched.append(t)
    print(f"================ {name} ({cid}) ================")
    print(f"Total unsolved: {len(unsolved)} | Matched: {len(matched)} | Unmatched: {len(unmatched)}")
    if matched:
        print("  MATCHED:", matched[:10], f"... (+{len(matched)-10})" if len(matched) > 10 else "")
    if unmatched:
        print("  UNMATCHED:", unmatched[:10], f"... (+{len(unmatched)-10})" if len(unmatched) > 10 else "")

with open("all_known_solutions.json", "w") as f:
    json.dump(all_known_sols, f, indent=2)
