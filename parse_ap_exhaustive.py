import re, json

with open("Newton_School_AP_Assignments_Solutions.md") as f:
    text = f.read()

# Let's inspect sections in this file
sections = re.findall(r'#+\s*(.*)', text)
print(f"Total markdown headers: {len(sections)}")
print("Sample headers:")
for s in sections[:25]:
    print(" -", s)

