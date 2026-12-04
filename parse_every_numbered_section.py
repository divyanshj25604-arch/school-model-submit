import re, json

with open("Newton_School_AP_Assignments_Solutions.md") as f:
    text = f.read()

# Pattern for every numbered question:
# ## <num>. <Title>
# Followed by question details and code blocks until next ##
sections = re.split(r'\n(?=##\s+\d+\.\s+)', text)
print(f"Total numbered sections found: {len(sections)}")

extracted = {}

for sec in sections:
    header_m = re.match(r'^##\s+\d+\.\s+([^\n]+)', sec)
    if not header_m:
        continue
    full_title = header_m.group(1).strip()
    clean_title = re.sub(r'\s*\([^)]*\)', '', full_title).strip()
    
    # Try finding Question ID or Hash
    qid_m = re.search(r'-\s+\*\*(?:Question ID|Hash):\*\*\s+`([^`]+)`', sec)
    qid = qid_m.group(1).strip() if qid_m else None
    
    # Extract all code blocks with their filenames
    files = {}
    
    # Sub-blocks separated by headers or filenames
    parts = re.split(r'\n(?=#{3,5}\s+|`?[a-zA-Z0-9_\-\./]+\.[a-zA-Z0-9]+`?)', sec)
    for p in parts:
        fn_m = re.search(r'`([a-zA-Z0-9_\-\./]+\.[a-zA-Z0-9]+)`', p)
        code_m = re.search(r'```(?:javascript|js|json|html|css)?\n(.*?)```', p, re.DOTALL)
        if fn_m and code_m:
            fn = fn_m.group(1).strip()
            if fn.startswith('/'):
                fn = fn[1:]
            if not fn.endswith('.md'):
                files[fn] = code_m.group(1).strip()
                
    if not files:
        # Check raw code blocks
        raw_code = re.findall(r'```(?:javascript|js|json|html|css)?\n(.*?)```', sec, re.DOTALL)
        if raw_code:
            files["src/index.js"] = raw_code[0].strip()
            
    if files:
        data = {
            "title": clean_title,
            "full_title": full_title,
            "qid": qid,
            "files": files
        }
        extracted[clean_title.lower()] = data
        extracted[full_title.lower()] = data
        if qid:
            extracted[qid] = data

print(f"Total extracted keys: {len(extracted)}")
with open("ap_every_single_solution.json", "w") as out:
    json.dump(extracted, out, indent=2)

