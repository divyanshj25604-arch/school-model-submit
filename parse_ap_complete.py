import re, json

with open("Newton_School_AP_Assignments_Solutions.md") as f:
    text = f.read()

# Let's inspect headers:
# 1) #### 1. Title or ### 1. Title
# 2) ## 1. Title
# 3) Problem Description / Implementation

lines = text.split('\n')
all_questions = []

cur_q = None
cur_files = {}
cur_file_name = "src/index.js"
in_code = False
code_lines = []

for line in lines:
    # Check for question header:
    # e.g. ## 1. ... or #### 1. ... or ### 1. ...
    m = re.match(r'^(#{2,4})\s+(?:\d+\.\s+)?(.*)', line)
    if m:
        h_title = m.group(2).strip()
        # ignore metadata headers
        if not any(h_title.lower().startswith(x) for x in ["subject", "assignment", "problem description", "solution", "request body", "requirements", "implementation", "note", "file:"]):
            if cur_q and cur_files:
                all_questions.append((cur_q, cur_files))
            cur_q = re.sub(r'\s*\([^)]*\)', '', h_title).strip()
            cur_files = {}
            cur_file_name = "src/index.js"
            continue

    # Check for filename
    fm = re.search(r'(?:Solution|File|Implementation)?\s*\(?`([^`\n]+\.[a-z0-9]+)`\)?', line)
    if fm and not line.strip().startswith('```'):
        cur_file_name = fm.group(1).strip()
        if cur_file_name.startswith('/'):
            cur_file_name = cur_file_name[1:]

    # Check code block fences
    if line.strip().startswith('```') and not in_code:
        in_code = True
        code_lines = []
    elif line.strip().startswith('```') and in_code:
        in_code = False
        code = '\n'.join(code_lines).strip()
        if code and cur_q:
            cur_files[cur_file_name] = code
            cur_file_name = "src/index.js" # reset default
    elif in_code:
        code_lines.append(line)

if cur_q and cur_files:
    all_questions.append((cur_q, cur_files))

print(f"Total questions parsed: {len(all_questions)}")
sol_dict = {}
for q, f in all_questions:
    sol_dict[q] = f
    sol_dict[q.lower()] = f

with open("ap_super_parsed.json", "w") as out:
    json.dump(sol_dict, out, indent=2)

print("Sample questions:")
for q, _ in all_questions[:20]:
    print(" -", q)

