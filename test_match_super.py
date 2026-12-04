import json

with open("unsolved_clbqs5nn2v57.json") as f:
    ap_unsolved = json.load(f)

with open("unsolved_xvm61g7z7ayt.json") as f:
    lab_unsolved = json.load(f)

with open("ap_super_parsed.json") as f:
    super_sols = json.load(f)

with open("ap_perfect_hash_sols.json") as f:
    hash_sols = json.load(f)

def match(title, qh):
    if qh in hash_sols:
        return True, "hash"
    t_clean = title.strip().lower()
    if t_clean in super_sols:
        return True, "exact"
    for k in super_sols:
        if k in t_clean or t_clean in k:
            return True, "substring"
    return False, None

print("=== AP - D matching ===")
matched_ap = 0
for u in ap_unsolved:
    ok, how = match(u['q_title'], u['q_hash'])
    if ok:
        matched_ap += 1
print(f"AP - D: {matched_ap} / {len(ap_unsolved)} matched")

print("=== AP Lab 2 - D matching ===")
matched_lab = 0
for u in lab_unsolved:
    ok, how = match(u['q_title'], u['q_hash'])
    if ok:
        matched_lab += 1
print(f"AP Lab 2 - D: {matched_lab} / {len(lab_unsolved)} matched")

