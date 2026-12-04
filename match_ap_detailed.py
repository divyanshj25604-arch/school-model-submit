import json

with open("unsolved_clbqs5nn2v57.json") as f:
    ap_unsolved = json.load(f)

with open("unsolved_xvm61g7z7ayt.json") as f:
    lab_unsolved = json.load(f)

with open("ap_all_detailed_extracted.json") as f:
    detailed = json.load(f)

with open("ap_super_parsed.json") as f:
    super_sols = json.load(f)

def get_sol(qh, title):
    if qh in detailed:
        return detailed[qh]["files"]
    t_clean = title.strip().lower()
    if t_clean in detailed:
        return detailed[t_clean]["files"]
    for k in detailed:
        if k in t_clean or t_clean in k:
            return detailed[k]["files"]
    if t_clean in super_sols:
        return super_sols[t_clean]
    for k in super_sols:
        if k in t_clean or t_clean in k:
            return super_sols[k]
    return None

matched_ap = sum(1 for u in ap_unsolved if get_sol(u['q_hash'], u['q_title']))
matched_lab = sum(1 for u in lab_unsolved if get_sol(u['q_hash'], u['q_title']))

print(f"AP - D: {matched_ap} / {len(ap_unsolved)} matched!")
print(f"AP Lab 2 - D: {matched_lab} / {len(lab_unsolved)} matched!")

