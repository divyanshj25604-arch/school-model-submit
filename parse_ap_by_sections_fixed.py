import re, json

with open("Newton_School_AP_Assignments_Solutions.md") as f:
    text = f.read()

# Let's split text by "---"
sections = text.split("\n---")
print(f"Total sections separated by ---: {len(sections)}")

solutions_by_qid = {}
solutions_by_title = {}

for s in sections:
    # Find Question ID
    qid_m = re.search(r"\*\*Question ID:\*\*\s+`?([a-zA-Z0-9_]+)`?(?:\s*/\s*`?([a-zA-Z0-9_]+)`?)?", s)
    # Find Title: ## <num>. <Title> or #### <num>. <Title>
    title_m = re.search(r"(?:##|####)\s+(?:\d+\.\s+)?([^\n]+)", s)
    
    title = title_m.group(1).strip() if title_m else None
    qid = qid_m.group(1).strip() if qid_m else None
    pgh = qid_m.group(2).strip() if (qid_m and qid_m.group(2)) else None

    # Find code blocks
    # Look for files and code
    code_matches = re.findall(r"(?:Solution\s*\(`([^`]+)`\)|`([^`]+)`[:\s]*|\*\*Solution[^\n]*\(`([^`]+)`\)\*\*|###\s+Solution[^\n]*\(`([^`]+)`\))\s*```(?:javascript|js|sql|json|bash)?\n([\s\S]*?)```", s)
    
    files_dict = {}
    if code_matches:
        for f1, f2, f3, f4, code in code_matches:
            fname = f1 or f2 or f3 or f4 or "main"
            files_dict[fname.strip()] = code.strip()
    else:
        # Fallback to any code blocks
        raw_blocks = re.findall(r"```(?:javascript|js|sql|json|bash)?\n([\s\S]*?)```", s)
        if raw_blocks:
            files_dict["main"] = raw_blocks[-1].strip()

    if files_dict and (title or qid):
        entry = {
            'title': title,
            'qid': qid,
            'pgh': pgh,
            'files': files_dict
        }
        if qid:
            solutions_by_qid[qid] = entry
        if title:
            solutions_by_title[title.lower()] = entry

print(f"Indexed by QID: {len(solutions_by_qid)}")
print(f"Indexed by Title: {len(solutions_by_title)}")
for qid, e in list(solutions_by_qid.items())[:15]:
    print(f"  {qid} -> {e['title']} (files: {list(e['files'].keys())})")

with open("ap_solutions_by_qid.json", "w") as f:
    json.dump(solutions_by_qid, f, indent=2)

with open("ap_solutions_by_title.json", "w") as f:
    json.dump(solutions_by_title, f, indent=2)

