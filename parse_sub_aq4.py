with open("Newton_School_AP_Assignments_Solutions.md") as f:
    text = f.read()

import re, json
matches = list(re.finditer(r"## (?:2[5-9]|30)\.", text))
print("Found matches:", len(matches))
answers = {}
for m in matches:
    idx = m.start()
    end_idx = text.find("## ", idx + 5)
    section = text[idx:end_idx] if end_idx != -1 else text[idx:]
    p1 = section.find("```text\n")
    if p1 != -1:
        p2 = section.find("\n```", p1 + 8)
        ans = section[p1+8:p2].strip()
        qid_m = re.search(r"Question ID:\s*`([a-z0-9]+)`", section)
        if qid_m:
            answers[qid_m.group(1)] = ans
            print(f"Extracted {qid_m.group(1)}: {len(ans)} chars")

with open("subjective_aq4_answers.json", "w") as f:
    json.dump(answers, f, indent=2)
print("Saved:", len(answers))
