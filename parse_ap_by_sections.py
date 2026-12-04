import re, json

with open("Newton_School_AP_Assignments_Solutions.md") as f:
    text = f.read()

# Pattern for questions:
# ## <number>. <Title>
# or #### <number>. <Title>
# Followed by - **Question ID:** `<qid>` / `<pgh>`
# and code blocks

pattern = r"(?:##|####)\s+(?:\d+\.\s+)?([^\n#]+)\n([\s\S]*?)(?=(?:\n##|\n####|\Z))"
matches = re.findall(pattern, text)
print(f"Matched {len(matches)} sections")

solutions_by_qid = {}
solutions_by_title = {}

for title, body in matches:
    title_clean = title.strip()
    # Extract Question ID if present
    qid_m = re.search(r"-\s+\*\*Question ID:\*\*\s+`?([a-zA-Z0-9_]+)`?(?:\s*/\s*`?([a-zA-Z0-9_]+)`?)?", body)
    qid = qid_m.group(1) if qid_m else None
    pgh = qid_m.group(2) if qid_m and qid_m.group(2) else None

    # Extract all code blocks with their file headers
    # E.g. ### Solution (`src/index.js`) \n ```...```
    # or - **Solution (`/src/middleware/validate.js`):** \n ```...```
    blocks = re.findall(r"(?:###\s+Solution[^\n]*\(`([^`]+)`\)|-\s+\*\*Solution[^\n]*\(`([^`]+)`\)\*\*|`([^`]+)`[:\s]*)\s*```(?:javascript|js|sql|json|bash)?\n([\s\S]*?)```", body)
    
    # If no named blocks, just find any code blocks
    if not blocks:
        simple_blocks = re.findall(r"```(?:javascript|js|sql|json|bash)?\n([\s\S]*?)```", body)
        if simple_blocks:
            blocks = [('', '', '', simple_blocks[-1])]

    files_dict = {}
    for f1, f2, f3, code in blocks:
        fname = f1 or f2 or f3 or "default"
        files_dict[fname.strip()] = code.strip()

    if files_dict:
        entry = {
            'title': title_clean,
            'qid': qid,
            'pgh': pgh,
            'files': files_dict
        }
        if qid:
            solutions_by_qid[qid] = entry
        solutions_by_title[title_clean.lower()] = entry

print(f"Total indexed by QID: {len(solutions_by_qid)}")
print(f"Total indexed by Title: {len(solutions_by_title)}")
for qid, e in list(solutions_by_qid.items())[:20]:
    print(f"  {qid} -> {e['title']} ({list(e['files'].keys())})")

with open("ap_solutions_by_qid.json", "w") as f:
    json.dump(solutions_by_qid, f, indent=2)

with open("ap_solutions_by_title.json", "w") as f:
    json.dump(solutions_by_title, f, indent=2)

