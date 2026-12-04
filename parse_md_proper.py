import re, json

with open("Newton_School_AP_Assignments_Solutions.md") as f:
    text = f.read()

# Let's inspect the headers pattern
headers = re.findall(r'(#{2,4}\s+[^\n]+)', text)
print(f"Total headers: {len(headers)}")
for h in headers[:40]:
    print(h)

