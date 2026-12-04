import re, json

with open("Newton_School_AP_Assignments_Solutions.md") as f:
    text = f.read()

# Match all occurrences of:
# ## <num>. <Title>
# ...
# - **Question ID:** `<qid>`
# - **Playground ID:** `<pgh>`
pattern = r'##\s+\d+\.\s+([^\n]+).*?-\s+\*\*Question ID:\*\*\s+`([^`]+)`.*?-\s+\*\*Playground ID:\*\*\s+`([^`]+)`'
matches = re.findall(pattern, text, re.DOTALL)
print(f"Total playground IDs found: {len(matches)}")

pgh_map = {}
for title, qid, pgh in matches:
    clean_title = re.sub(r'\s*\([^)]*\)', '', title).strip()
    pgh_map[qid.strip()] = {
        "title": clean_title,
        "qid": qid.strip(),
        "pgh": pgh.strip()
    }
    pgh_map[clean_title.lower()] = {
        "title": clean_title,
        "qid": qid.strip(),
        "pgh": pgh.strip()
    }

with open("accepted_playgrounds.json", "w") as f:
    json.dump(pgh_map, f, indent=2)

print("Sample mappings:")
for k in list(pgh_map.keys())[:15]:
    if len(k) == 12: # qid
        print(f" - {pgh_map[k]['title']} ({k}) -> {pgh_map[k]['pgh']}")

