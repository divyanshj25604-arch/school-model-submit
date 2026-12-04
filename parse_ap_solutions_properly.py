import re, json

with open("Newton_School_AP_Assignments_Solutions.md") as f:
    text = f.read()

solutions = {}

# 1. Match "## <num>. <Title>" followed by content until next "## "
sections = re.split(r"\n##\s+(?:\d+\.\s+)?", text)
for s in sections[1:]:
    lines = s.strip().split("\n")
    title = lines[0].strip()
    # Check if this title is an actual question title
    # Look for code blocks inside
    # Find all solutions
    code_blocks = re.findall(r"(?:###\s+Solution[^\n]*|Solution[^\n]*|\*\*Solution[^\n]*)\s*```(?:javascript|js|sql|json)?\n([\s\S]*?)```", s)
    if code_blocks:
        solutions[title] = code_blocks[-1].strip()

# 2. Also match "#### <num>. <Title>"
h4_sections = re.split(r"\n####\s+(?:\d+\.\s+)?", text)
for s in h4_sections[1:]:
    lines = s.strip().split("\n")
    title = lines[0].strip()
    code_blocks = re.findall(r"```(?:javascript|js|sql|json)?\n([\s\S]*?)```", s)
    if code_blocks and title not in solutions:
        solutions[title] = code_blocks[-1].strip()

print(f"Extracted {len(solutions)} AP solutions:")
for k in sorted(solutions.keys()):
    print("  *", k)

with open("ap_solutions_indexed.json", "w") as f:
    json.dump(solutions, f, indent=2)

