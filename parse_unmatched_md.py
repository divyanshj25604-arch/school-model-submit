import re, json

with open("Newton_School_AP_Assignments_Solutions.md") as f:
    text = f.read()

# Let's inspect the 139 numbered sections:
sections = re.split(r'\n(?=##\s+\d+\.\s+)', text)

parsed = {}
for sec in sections:
    lines = sec.strip().split('\n')
    header_m = re.match(r'^##\s+\d+\.\s+([^\n]+)', lines[0])
    if not header_m:
        continue
    full_header = header_m.group(1).strip()
    # clean header
    clean_title = re.sub(r'\s*\([^)]*\)', '', full_header).strip()
    
    hash_m = re.search(r'-\s+\*\*Hash:\*\*\s+`([^`]+)`', sec)
    qh = hash_m.group(1).strip() if hash_m else None
    
    # Extract code
    # Check if there is explicit filename or code block
    files = {}
    blocks = re.findall(r'(?:`([^`\n]+\.[a-z]+)`\s*\n+)?```(?:javascript|js|json)?\n(.*?)```', sec, re.DOTALL)
    for fpath, code in blocks:
        path = fpath.strip() if fpath else "src/index.js"
        files[path] = code.strip()
        
    if files:
        parsed[clean_title] = {
            "qh": qh,
            "title": clean_title,
            "files": files
        }

print(f"Total extracted: {len(parsed)}")
print("Sample parsed titles:")
for k in list(parsed.keys())[:15]:
    print(" -", k, "->", list(parsed[k]["files"].keys()))

with open("ap_all_numbered_clean.json", "w") as f:
    json.dump(parsed, f, indent=2)

