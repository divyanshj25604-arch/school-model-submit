import re, json

with open("Newton_School_AP_Assignments_Solutions.md") as f:
    text = f.read()

# Instead of splitting only on ##, split on any line starting with:
# ## <num>.
# or #### <num>.
# or ### <num>.
pattern = r'\n(?=#{2,4}\s+\d+\.\s+)'
sections = re.split(pattern, text)
print(f"Total sections found: {len(sections)}")

extracted = {}
for sec in sections:
    first_line = sec.strip().split('\n')[0]
    m = re.match(r'^#{2,4}\s+\d+\.\s+([^\n]+)', first_line)
    if not m:
        continue
    raw_title = m.group(1).strip()
    clean_title = re.sub(r'\s*\([^)]*\)', '', raw_title).strip()
    
    # QID or Hash
    qid_m = re.search(r'-\s+\*\*(?:Question ID|Hash):\*\*\s+`([^`]+)`', sec)
    qid = qid_m.group(1).strip() if qid_m else None
    
    # Files
    files = {}
    # Look for files
    # Solution (`src/index.js`) or #### `routes/devices.router.js`
    parts = re.split(r'\n(?=#{3,5}\s+|(?:Solution|File|Implementation)\s*\(?`|`[a-zA-Z0-9_\-\./]+\.[a-zA-Z0-9]+`)', sec)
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
        code_m = re.search(r'```(?:javascript|js|json|html|css)?\n(.*?)```', sec, re.DOTALL)
        if code_m:
            files["src/index.js"] = code_m.group(1).strip()
            
    if files:
        data = {
            "title": clean_title,
            "raw_title": raw_title,
            "qid": qid,
            "files": files
        }
        extracted[clean_title.lower()] = data
        extracted[raw_title.lower()] = data
        if qid:
            extracted[qid] = data

print(f"Total extracted keys: {len(extracted)}")
with open("ap_exhaustive_v2.json", "w") as out:
    json.dump(extracted, out, indent=2)

