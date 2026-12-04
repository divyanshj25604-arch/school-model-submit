import re

with open("Newton_School_Assignments_Solutions.md", "r") as f:
    content = f.read()

# Let's see how solutions are structured in Newton_School_Assignments_Solutions.md
lines = content.splitlines()
print(f"Total lines: {len(lines)}")
headers = [line for line in lines if line.startswith("#")]
print("Sample headers (first 25):")
for h in headers[:25]:
    print(" ", h)
