import re, json

with open("Newton_School_AP_Assignments_Solutions.md") as f:
    text = f.read()

# Let's inspect where code blocks are in the first 200,000 characters
code_blocks = re.findall(r'```(?:javascript|js|json)?\n(.*?)```', text[:201742], re.DOTALL)
print(f"Total code blocks before pos 201742: {len(code_blocks)}")

# What headers precede them?
headers_before = re.findall(r'#{1,4}\s+([^\n]+)', text[:201742])
print(f"Total headers before pos 201742: {len(headers_before)}")
print("Sample headers before pos 201742:")
for h in headers_before[:30]:
    print(" -", h)

