import json

with open("unsolved_iwifu91eaccy.json") as f:
    unsolved = json.load(f)

with open("all_known_solutions.json") as f:
    all_sols = json.load(f)

print(f"Total unsolved in DE - D: {len(unsolved)}")
for u in unsolved:
    t = u['q_title'].strip()
    match = None
    for k in all_sols:
        if k.lower() == t.lower():
            match = k
            break
    if not match:
        for k in all_sols:
            if k.lower() in t.lower() or t.lower() in k.lower():
                match = k
                break
    print(f"- {t} ({u['q_hash']}): matched -> '{match}'")

