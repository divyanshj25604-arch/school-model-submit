with open("Newton_School_AP_Assignments_Solutions.md") as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if l.startswith("## ") or l.startswith("### "):
        print(f"Line {i+1}: {l.strip()}")
