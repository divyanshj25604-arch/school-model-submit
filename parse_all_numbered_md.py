import re, json

with open("Newton_School_AP_Assignments_Solutions.md") as f:
    text = f.read()

# Pattern: ## <number>. <title>
# followed by: - **Hash:** `<hash>`
# followed by: ```javascript ... ``` or Solution (`path`) ... ``` ... ```

sections = re.split(r'\n(?=##\s+\d+\.\s+)', text)
print(f"Total numbered sections found: {len(sections)}")

solutions_by_hash = {}
solutions_by_title = {}

for sec in sections:
    header_m = re.match(r'^##\s+\d+\.\s+([^\n(]+)(?:\(([^)]+)\))?', sec)
    if not header_m:
        continue
    raw_title = header_m.group(1).strip()
    
    hash_m = re.search(r'-\s+\*\*Hash:\*\*\s+`([^`]+)`', sec)
    qh = hash_m.group(1).strip() if hash_m else None
    
    # Extract file and code
    # Check if there is explicit filename e.g. (`src/index.js`) or (`routes/...`)
    files = {}
    code_blocks = re.findall(r'(?:###|####)?\s*(?:Implementation|Solution|File)?\s*\(?`([^`\n]+\.[a-z]+)`\)?\s*\n+```(?:javascript|js|json)?\n(.*?)```', sec, re.DOTALL)
    if code_blocks:
        for fpath, code in code_blocks:
            files[fpath.strip()] = code.strip()
    else:
        # Check all ```javascript ... ```
        raw_blocks = re.findall(r'```(?:javascript|js|json)?\n(.*?)```', sec, re.DOTALL)
        if raw_blocks:
            files["src/index.js"] = raw_blocks[0].strip()
            
    if files:
        if qh:
            solutions_by_hash[qh] = files
        solutions_by_title[raw_title.lower()] = files

print(f"Parsed {len(solutions_by_hash)} solutions by hash and {len(solutions_by_title)} by title!")
print("Sample parsed hashes:", list(solutions_by_hash.keys())[:10])

with open("ap_perfect_hash_sols.json", "w") as f:
    json.dump(solutions_by_hash, f, indent=2)

with open("ap_perfect_title_sols.json", "w") as f:
    json.dump(solutions_by_title, f, indent=2)

