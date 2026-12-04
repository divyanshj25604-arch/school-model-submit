import re, json

with open("Newton_School_Assignments_Solutions.md") as f:
    text = f.read()

# Let's inspect sections in Newton_School_Assignments_Solutions.md
sections = re.findall(r'#+\s*(.*)', text)
print(f"Total headers in general solutions file: {len(sections)}")
print("Sample headers:")
for s in sections[:30]:
    print(" -", s)

