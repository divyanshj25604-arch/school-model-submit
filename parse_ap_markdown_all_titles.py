import re, json

with open("Newton_School_AP_Assignments_Solutions.md") as f:
    text = f.read()

# Let's search for every line that defines a problem or assignment
# Common patterns:
# ## <num>. <Title>
# #### <num>. <Title>
# ### <Title>
titles_found = []
for line in text.split("\n"):
    m = re.match(r"^(?:##|###|####)\s+(?:\d+\.\s+)?([^\n#]+)", line)
    if m:
        t = m.group(1).strip()
        if not any(skip in t.lower() for skip in ['assignment:', 'problem description', 'solution', 'request body', 'requirements', 'endpoints', 'implementation', 'rules:']):
            titles_found.append(t)

print(f"Total candidate problem titles in md: {len(titles_found)}")
print("Sample:", titles_found[:30])

with open("ap_all_questions_d.txt") as f:
    all_d = f.read()

# Extract all question titles from ap_all_questions_d.txt
q_titles_d = re.findall(r"qh: \w+ \| ([^|]+) \|", all_d)
q_titles_d = [q.strip() for q in q_titles_d]
print(f"Total questions in AP D + AP Lab D: {len(q_titles_d)}")

matched = []
for q in q_titles_d:
    for t in titles_found:
        if q.lower() == t.lower() or q.lower() in t.lower() or t.lower() in q.lower():
            matched.append((q, t))
            break

print(f"Matched questions count: {len(matched)} / {len(q_titles_d)}")
for q, t in matched[:30]:
    print(f"  + {q}  <===>  {t}")
