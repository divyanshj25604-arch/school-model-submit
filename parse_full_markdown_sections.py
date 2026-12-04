import re, json

with open("Newton_School_AP_Assignments_Solutions.md") as f:
    text = f.read()

# Let's split markdown into all sections that start with "## " or "### Assignment:"
# Actually, let's look for each question block:
# Look for "- **Assignment:**" or "- **Question ID:**" or problem headings

sections = re.split(r"\n(?=## |\n### Assignment:)", text)
print(f"Total sections: {len(sections)}")

extracted = {}

for s in sections:
    # find all code blocks
    # see what question title it has
    title_m = re.search(r"(?:##\s+(?:\d+\.\s+)?([^\n]+)|###\s+(?:\d+\.\s+)?([^\n]+))", s)
    if not title_m:
        continue
    title = (title_m.group(1) or title_m.group(2)).strip()
    if "assignment:" in title.lower():
        # Check subheadings inside this assignment block
        sub_items = re.split(r"\n(?=#### |\n## )", s)
        for sub in sub_items:
            sub_title_m = re.search(r"(?:####|##)\s+(?:\d+\.\s+)?([^\n]+)", sub)
            if not sub_title_m:
                continue
            st = sub_title_m.group(1).strip()
            # find code blocks in sub
            cb = re.findall(r"```(?:javascript|js|sql|json|bash)?\n([\s\S]*?)```", sub)
            if cb:
                extracted[st] = {
                    'title': st,
                    'code': cb[-1].strip(),
                    'raw': sub[:300]
                }
    else:
        cb = re.findall(r"```(?:javascript|js|sql|json|bash)?\n([\s\S]*?)```", s)
        if cb:
            extracted[title] = {
                'title': title,
                'code': cb[-1].strip(),
                'raw': s[:300]
            }

print(f"Total extracted question blocks: {len(extracted)}")
for k in sorted(extracted.keys())[:30]:
    print("  *", k)

with open("all_ap_extracted_clean.json", "w") as f:
    json.dump(extracted, f, indent=2)

