import re, json

with open("Newton_School_AP_Assignments_Solutions.md") as f:
    text = f.read()

# Questions are either:
# 1) ## <num>. <Title>
# 2) #### <num>. <Title>
# Let's split by these main question headers!

pattern = r'\n(?=#{2,4}\s+(?:\d+\.\s+)?(?!(?:Problem Description|Solution|Request Body|Requirements|File|Note|Assignment:))[A-Z0-9][^\n]+)'

chunks = re.split(pattern, text)
print(f"Total chunks: {len(chunks)}")

parsed = {}
for chunk in chunks:
    lines = chunk.strip().split('\n')
    header = lines[0]
    m = re.match(r'^#{2,4}\s+(?:\d+\.\s+)?(.*)', header)
    if not m:
        continue
    title = m.group(1).strip()
    
    # Check for file solutions in this chunk
    # e.g. Solution (`src/index.js`) or `routes/devices.router.js`
    # or ```javascript ... ```
    files = {}
    
    # Try finding explicit file blocks
    # e.g. #### `routes/devices.router.js` followed by ```js ... ```
    # or Solution (`src/index.js`) followed by ```javascript ... ```
    subblocks = re.split(r'\n(?=#{2,5}\s+|(?:Solution|File))', chunk)
    for sb in subblocks:
        fm = re.search(r'(?:Solution|File)?\s*\(?`([^`]+\.[a-z]+)`\)?', sb)
        code_m = re.search(r'```(?:javascript|js|json|ts)?\n(.*?)```', sb, re.DOTALL)
        if fm and code_m:
            files[fm.group(1).strip()] = code_m.group(1).strip()
            
    if not files:
        # maybe single code block under the question
        code_m = re.search(r'```(?:javascript|js|json|ts)?\n(.*?)```', chunk, re.DOTALL)
        if code_m:
            files["src/index.js"] = code_m.group(1).strip()
            
    if files:
        parsed[title] = files

print(f"Successfully extracted {len(parsed)} questions with solutions!")
for k in list(parsed.keys())[:20]:
    print(" -", k, "->", list(parsed[k].keys()))

with open("ap_all_extracted_solutions.json", "w") as f:
    json.dump(parsed, f, indent=2)

