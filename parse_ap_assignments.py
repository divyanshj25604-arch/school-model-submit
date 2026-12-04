import re, json

with open("Newton_School_AP_Assignments_Solutions.md") as f:
    text = f.read()

# Split by "### "
chunks = re.split(r"\n###\s+", text)
asg_entries = []
print(f"Total chunks: {len(chunks)}")
for c in chunks[1:]:
    lines = c.strip().split("\n")
    header = lines[0].strip()
    # Check if header has Assignment: ... or problem title
    asg_entries.append({
        'header': header,
        'content': c
    })

print(f"Found {len(asg_entries)} assignment chunks:")
for i, a in enumerate(asg_entries):
    print(f"[{i}] {a['header'][:80]}")

with open("asg_entries.json", "w") as f:
    json.dump(asg_entries, f, indent=2)

