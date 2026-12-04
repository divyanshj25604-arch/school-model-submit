import json, re

# Let's search previous accepted submissions for SQL questions in the transcript
sql_solutions = {}

with open("/Users/shreyansh/.gemini/antigravity/brain/adf982ef-99f7-47f6-8f6e-1f9796d89db0/.system_generated/logs/transcript.jsonl", "r") as f:
    for line in f:
        if "language_id" in line and ("SELECT" in line or "select" in line or "CREATE" in line or "create" in line or "INSERT" in line or "insert" in line):
            # Extract JSON objects or python scripts containing SQL queries
            # Look for source_code
            matches = re.findall(r'\\"source_code\\":\s*\\"(.*?)\\"', line)
            for m in matches:
                # clean up escape chars
                code = m.encode().decode('unicode_escape')
                if len(code) > 10 and any(kw in code.upper() for kw in ['SELECT', 'CREATE', 'INSERT', 'UPDATE', 'ALTER']):
                    # Check if there is a pgh or title
                    pgh_match = re.search(r'/h/([a-z0-9]{12})/', line)
                    pgh = pgh_match.group(1) if pgh_match else None
                    if pgh:
                        sql_solutions[pgh] = code

print(f"Found {len(sql_solutions)} SQL solutions mapped to pgh in transcript:")
for k in list(sql_solutions.keys())[:10]:
    print(" ", k, "->", repr(sql_solutions[k][:40]))
