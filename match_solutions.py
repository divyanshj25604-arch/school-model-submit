import json, re

# Load solutions from Newton_School_AP_Assignments_Solutions.md
with open("Newton_School_AP_Assignments_Solutions.md") as f:
    ap_md = f.read()

# Load solutions from Newton_School_Assignments_Solutions.md
with open("Newton_School_Assignments_Solutions.md") as f:
    de_md = f.read()

# Parse AP md: titles and code blocks
ap_solutions = {}
sections = re.split(r"(?:###|####)\s+(?:\d+\.\s+)?", ap_md)
for s in sections[1:]:
    lines = s.strip().split("\n")
    title = lines[0].strip()
    m = re.search(r"```(?:java|python|javascript|sql|cpp|c)?\n([\s\S]*?)```", s)
    if m:
        ap_solutions[title] = m.group(1).strip()

# Parse DE md
de_solutions = {}
sections = re.split(r"(?:###|####)\s+(?:\d+\.\s+)?", de_md)
for s in sections[1:]:
    lines = s.strip().split("\n")
    title = lines[0].strip()
    m = re.search(r"```(?:javascript|sql|mongodb|js)?\n([\s\S]*?)```", s)
    if m:
        de_solutions[title] = m.group(1).strip()

print(f"Loaded {len(ap_solutions)} AP solutions, {len(de_solutions)} DE solutions")

# Also let's check matches against our unsolved files
courses = [
    ("AP - D", "clbqs5nn2v57"),
    ("AP Lab 2 - D", "xvm61g7z7ayt"),
    ("DE - D", "iwifu91eaccy"),
    ("DE Lab 2 - D", "03tas891y9kp")
]

for name, cid in courses:
    with open(f"unsolved_{cid}.json") as f:
        unsolved = json.load(f)
    match_ap = 0
    match_de = 0
    for u in unsolved:
        t = u['q_title'].strip()
        if t in ap_solutions:
            match_ap += 1
        elif t in de_solutions:
            match_de += 1
    print(f"{name} ({cid}): Total {len(unsolved)} unsolved -> AP Matches: {match_ap}, DE Matches: {match_de}")

