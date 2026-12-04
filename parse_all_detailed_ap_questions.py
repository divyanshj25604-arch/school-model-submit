import re, json

with open("Newton_School_AP_Assignments_Solutions.md") as f:
    text = f.read()

# Questions in this format start with:
# ## <num>. <Title>
# - **Assignment:** ...
# - **Question ID:** `<qid>`
# - **Playground ID:** `<pgh>`
# - **Files Modified:** `...`
# ...
# followed by files and code blocks!

sections = re.split(r'\n(?=##\s+\d+\.\s+)', text)
print(f"Total numbered sections: {len(sections)}")

extracted = {}
for s in sections:
    header_m = re.match(r'^##\s+\d+\.\s+([^\n]+)', s)
    if not header_m:
        continue
    title = header_m.group(1).strip()
    
    qid_m = re.search(r'-\s+\*\*(?:Question ID|Hash):\*\*\s+`([^`]+)`', s)
    qid = qid_m.group(1).strip() if qid_m else None
    
    # Extract files
    # Code blocks can be:
    # ### `src/eventManager.js`
    # ```javascript
    # ...
    # ```
    # or #### `src/index.js`
    # or Solution (`src/index.js`)
    # or just a single ```javascript
    files = {}
    
    # Find all file sections
    file_chunks = re.split(r'\n(?=#{3,5}\s+|(?:Solution|File|Implementation)\s*\(?`)', s)
    for fc in file_chunks:
        fm = re.search(r'(?:`([^`\n]+\.[a-zA-Z0-9]+)`|\(?`([^`\n]+\.[a-zA-Z0-9]+)`\)?)', fc)
        code_m = re.search(r'```(?:javascript|js|json|html|css)?\n(.*?)```', fc, re.DOTALL)
        if fm and code_m:
            fpath = (fm.group(1) or fm.group(2)).strip()
            if fpath.startswith('/'):
                fpath = fpath[1:]
            files[fpath] = code_m.group(1).strip()
            
    if not files:
        code_blocks = re.findall(r'```(?:javascript|js|json|html|css)?\n(.*?)```', s, re.DOTALL)
        if code_blocks:
            files["src/index.js"] = code_blocks[0].strip()
            
    if files:
        item = {
            "title": title,
            "qid": qid,
            "files": files
        }
        extracted[title.lower()] = item
        if qid:
            extracted[qid] = item

print(f"Total extracted: {len(extracted)}")
with open("ap_all_detailed_extracted.json", "w") as out:
    json.dump(extracted, out, indent=2)

