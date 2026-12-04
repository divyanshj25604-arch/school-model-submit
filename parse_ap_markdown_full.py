import re, json

with open("Newton_School_AP_Assignments_Solutions.md") as f:
    text = f.read()

# Let's find all #### <number>. <title>
items = re.findall(r"####\s+(?:\d+\.\s+)?([^\n]+)\n([\s\S]*?)(?=\n####|\n###|\Z)", text)
ap_db = {}
print(f"Found {len(items)} items in AP markdown")
for title, body in items:
    title_clean = title.strip()
    # find all code blocks
    code_blocks = re.findall(r"(?:-\s+\*\*Solution[^\*]*\*\*[:\s]*|`([^`]+)`[:\s]*)?\s*```(?:javascript|js|sql|json)?\n([\s\S]*?)```", body)
    ap_db[title_clean] = {
        'title': title_clean,
        'body': body[:200],
        'blocks': code_blocks
    }
    print(f"  * {title_clean} (blocks: {len(code_blocks)})")

with open("ap_parsed_db.json", "w") as f:
    json.dump(ap_db, f, indent=2)

