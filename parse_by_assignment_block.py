import re, json

with open("Newton_School_AP_Assignments_Solutions.md") as f:
    text = f.read()

# Pattern for assignment blocks:
# Assignment: <title>
# followed by questions
asg_blocks = re.split(r'\n(?=(?:###|##)?\s*Assignment:\s*)', text)
print(f"Total assignment blocks: {len(asg_blocks)}")

q_solutions = {}

for ab in asg_blocks:
    # First line has assignment title
    asg_m = re.search(r'Assignment:\s*([^\n]+)', ab)
    if not asg_m:
        continue
    asg_title = asg_m.group(1).strip()
    
    # Within this block, split by questions:
    # e.g. #### <number>. <question_title> or ## <number>. <question_title>
    # or 1. <question_title>
    q_chunks = re.split(r'\n(?=#{2,4}\s+\d+\.\s+|\d+\.\s+[A-Z])', ab)
    for qc in q_chunks:
        header_m = re.match(r'^(?:#{2,4}\s+)?(?:\d+\.\s+)?([^\n]+)', qc)
        if not header_m:
            continue
        q_title = header_m.group(1).strip()
        if "assignment:" in q_title.lower():
            continue
            
        # Clean title
        clean_q = re.sub(r'\s*\([^)]*\)', '', q_title).strip()
        
        # Check files and code
        files = {}
        # Pattern: Solution (`path`) ... ``` ... ``` or `path` ... ``` ... ```
        f_parts = re.split(r'\n(?=#{3,5}\s+|(?:Solution|File|Implementation)\s*\(?`|`[a-zA-Z0-9_\-\./]+\.[a-zA-Z0-9]+`)', qc)
        for fp in f_parts:
            fn_m = re.search(r'`([a-zA-Z0-9_\-\./]+\.[a-zA-Z0-9]+)`', fp)
            code_m = re.search(r'```(?:javascript|js|json|html|css)?\n(.*?)```', fp, re.DOTALL)
            if fn_m and code_m:
                fn = fn_m.group(1).strip()
                if fn.startswith('/'):
                    fn = fn[1:]
                if not fn.endswith('.md'):
                    files[fn] = code_m.group(1).strip()
                    
        if not files:
            raw_codes = re.findall(r'```(?:javascript|js|json|html|css)?\n(.*?)```', qc, re.DOTALL)
            if raw_codes:
                files["src/index.js"] = raw_codes[0].strip()
                
        if files:
            q_solutions[clean_q.lower()] = {
                "title": clean_q,
                "asg": asg_title,
                "files": files
            }

print(f"Total unique questions mapped: {len(q_solutions)}")
print("Sample mapped questions:")
for k in list(q_solutions.keys())[:20]:
    print(" -", q_solutions[k]["title"], "->", list(q_solutions[k]["files"].keys()))

with open("ap_assignment_block_sols.json", "w") as out:
    json.dump(q_solutions, out, indent=2)

