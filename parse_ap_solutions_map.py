import re, json

with open("Newton_School_AP_Assignments_Solutions.md") as f:
    text = f.read()

# Let's split by "### Assignment:"
assignments = re.split(r"(?:###|##)\s+(?:Assignment:\s*)?", text)
print(f"Found {len(assignments)} assignment sections in markdown")

# We can also map by question titles directly.
# Let's see how question titles are represented in the md:
# Usually:
# #### 1. <Title>
# or ### <Title>
# or ## <num>. <Title>

title_blocks = re.findall(r"(?:##|###|####)\s+(?:\d+\.\s+)?([^\n#]+)\n([\s\S]*?)(?=(?:\n##|\n###|\n####|\Z))", text)
print(f"Found {len(title_blocks)} candidate blocks")

extracted_solutions = {}
for raw_title, body in title_blocks:
    title = raw_title.strip()
    if any(k in title.lower() for k in ["problem description", "solution", "requirements", "request body", "implementation", "subject:"]):
        continue
    # find files and code
    # Often: - **Solution (`<filepath>`):** \n ```<lang> ... ```
    # or `path`: \n ``` ... ```
    # or just ``` ... ```
    codes = re.findall(r"(?:`([^`]+)`|\*\*([^\*]+)\*\*)?[\s\S]*?```(?:javascript|js|sql|json|cpp|python|bash)?\n([\s\S]*?)```", body)
    if codes:
        # Save solution
        # If there are multiple code blocks for multiple files, save them
        files_dict = {}
        for fn1, fn2, code in codes:
            fn = fn1 or fn2 or "main"
            files_dict[fn.strip()] = code.strip()
        extracted_solutions[title] = files_dict

print(f"Mapped solutions for {len(extracted_solutions)} titles")
for k in sorted(extracted_solutions.keys())[:30]:
    print("  *", k, f"({len(extracted_solutions[k])} files)")

with open("ap_extracted_solutions.json", "w") as f:
    json.dump(extracted_solutions, f, indent=2)

