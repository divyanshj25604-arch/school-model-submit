import re, json

with open("Newton_School_AP_Assignments_Solutions.md") as f:
    text = f.read()

# Let us load all unsolved for AP - D and AP Lab - D
with open("unsolved_clbqs5nn2v57.json") as f:
    ap_unsolved = json.load(f)

with open("unsolved_xvm61g7z7ayt.json") as f:
    ap_lab_unsolved = json.load(f)

all_target_qs = {}
for u in ap_unsolved + ap_lab_unsolved:
    all_target_qs[u['q_title'].strip()] = u

print(f"Total unique target questions: {len(all_target_qs)}")

# Let's search each target question title in markdown
found_solutions = {}

for title in all_target_qs.keys():
    # Find position of title
    # Pattern: title followed by body up to next title or section
    pattern = re.escape(title) + r"[\s\S]*?(?=(?:\n##|\n###|\n####|\Z))"
    # Search for all matches
    matches = [m.start() for m in re.finditer(re.escape(title), text, re.IGNORECASE)]
    if not matches:
        continue

    # For each match, inspect following text
    for pos in matches:
        sub = text[pos:pos+4000]
        # find code blocks in sub
        code_blocks = re.findall(r"(?:###\s+Solution[^\n]*\(`([^`]+)`\)|-\s+\*\*Solution[^\n]*\(`([^`]+)`\)\*\*|`([^`]+)`[:\s]*|Solution Code\s*\(`([^`]+)`\)|Implementation\s*\(`([^`]+)`\))\s*```(?:javascript|js|sql|json|bash)?\n([\s\S]*?)```", sub)
        if not code_blocks:
            # check simple code blocks
            raw = re.findall(r"```(?:javascript|js|sql|json|bash)?\n([\s\S]*?)```", sub)
            if raw:
                code_blocks = [('', '', '', '', '', raw[0])]
        
        if code_blocks:
            files_dict = {}
            for f1, f2, f3, f4, f5, code in code_blocks:
                fn = f1 or f2 or f3 or f4 or f5 or "main"
                files_dict[fn.strip()] = code.strip()
            found_solutions[title] = files_dict
            break

print(f"Found code solutions for {len(found_solutions)} questions:")
for k in sorted(found_solutions.keys()):
    print("  *", k, f"({list(found_solutions[k].keys())})")

with open("ap_exhaustive_solutions.json", "w") as f:
    json.dump(found_solutions, f, indent=2)

