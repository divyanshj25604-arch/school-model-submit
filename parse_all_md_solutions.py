import re, json

with open("Newton_School_AP_Assignments_Solutions.md") as f:
    text = f.read()

# Pattern for assignment blocks and questions
# Assignments typically start with:
# Assignment: <title>
# followed by:
# ### <number>. <question_title>
# or ## <number>. <question_title>
# and solutions inside ```javascript or ```json or ```js with file paths like Solution (`src/index.js`)

questions = {}

# Split by headers that look like:
# ## 1. Question Title or ### 1. Question Title or ### Question Title
# Let's inspect the exact pattern:
q_blocks = re.split(r'\n(?=#{1,4}\s+(?:\d+\.\s+)?\w+)', text)

current_q = None
for block in q_blocks:
    header_m = re.match(r'^(#{1,4})\s+(?:\d+\.\s+)?([^\n]+)', block)
    if not header_m:
        continue
    h_level = len(header_m.group(1))
    h_title = header_m.group(2).strip()
    
    # Check if this block contains solutions (code blocks)
    # Match patterns like: Solution (`src/index.js`)
    # ```javascript
    # ...
    # ```
    sol_matches = re.findall(r'(?:Solution|File):\s*`([^`]+)`\s*\n+```(?:javascript|js|json|typescript|ts|html|css)?\n(.*?)```', block, re.DOTALL)
    if not sol_matches:
        # maybe single code block
        code_blocks = re.findall(r'```(?:javascript|js|json|typescript|ts|html|css)?\n(.*?)```', block, re.DOTALL)
        if code_blocks and ("Question" in h_title or not any(x in h_title.lower() for x in ["subject", "assignment", "problem description", "requirements"])):
            files = {"src/index.js": code_blocks[0].strip()}
            questions[h_title] = files
    else:
        files = {}
        for fpath, code in sol_matches:
            files[fpath.strip()] = code.strip()
        questions[h_title] = files

print(f"Parsed {len(questions)} questions from Markdown!")
sample_keys = list(questions.keys())[:15]
for k in sample_keys:
    print(" -", k, "->", list(questions[k].keys()))

with open("ap_all_parsed_from_md.json", "w") as out:
    json.dump(questions, out, indent=2)

