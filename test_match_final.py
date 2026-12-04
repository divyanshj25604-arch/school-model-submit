import json

with open("unsolved_clbqs5nn2v57.json") as f:
    ap_unsolved = json.load(f)

with open("ap_every_single_solution.json") as f:
    all_sols = json.load(f)

matched = []
unmatched = []

for u in ap_unsolved:
    title = u['q_title'].strip()
    qh = u['q_hash']
    sol = None
    if qh in all_sols:
        sol = all_sols[qh]
    elif title.lower() in all_sols:
        sol = all_sols[title.lower()]
    else:
        for k, v in all_sols.items():
            if k in title.lower() or title.lower() in k:
                sol = v
                break
    if sol:
        matched.append((title, qh, sol['files'].keys()))
    else:
        unmatched.append((title, qh))

print(f"MATCHED: {len(matched)}")
print(f"UNMATCHED: {len(unmatched)}")
print("\nSample Matched:")
for m in matched[:15]:
    print(" -", m[0], "->", list(m[2]))

print("\nSample Unmatched:")
for um in unmatched[:15]:
    print(" -", um[0])

