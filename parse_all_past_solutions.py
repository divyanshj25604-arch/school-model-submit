import glob, re, json

past_solutions = {}

for fpath in glob.glob("solve*.py"):
    with open(fpath) as f:
        content = f.read()
    # Match tuples: ("title", """code""") or dicts: {'title': ..., 'code': ...} or (asg, qh, code)
    # 1. ("pgh", "Title", """code""")
    m1 = re.findall(r'\(\s*"[^"]+",\s*"([^"]+)",\s*"""([\s\S]*?)"""\s*\)', content)
    for title, code in m1:
        past_solutions[title.strip()] = code.strip()

    # 2. {'title': '...', ..., 'code': """..."""}
    m2 = re.findall(r"['\"]title['\"]\s*:\s*['\"]([^'\"]+)['\"][\s\S]*?['\"]code['\"]\s*:\s*(?:\"\"\"|r\"\"\")([\s\S]*?)\"\"\"", content)
    for title, code in m2:
        past_solutions[title.strip()] = code.strip()

print(f"Extracted {len(past_solutions)} past solutions from solve_*.py:")
for k in sorted(past_solutions.keys()):
    print("  *", k)

with open("past_solutions_extracted.json", "w") as f:
    json.dump(past_solutions, f, indent=2)
