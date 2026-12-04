import json

with open('unsolved_slkd5rvcrs67.json') as f:
    unsolved = json.load(f)

with open('accepted_playgrounds.json') as f:
    accepted = json.load(f)

with open('subjective_event_loop_answers.json') as f:
    subj_el = json.load(f)

with open('ap_every_single_solution.json') as f:
    every_sol = json.load(f)

print('accepted keys sample:', list(accepted.keys())[:5])
print('subj_el keys:', list(subj_el.keys()))
print('every_sol type:', type(every_sol), 'len:', len(every_sol))

matched_ref = 0
matched_subj = 0
unmatched = []

for u in unsolved:
    qh = u['question_hash']
    title = u['question_title'].strip()
    tlow = title.lower()
    if u['type'] == 'subjective':
        m = subj_el.get(qh) or subj_el.get(title) or subj_el.get(tlow)
        if m:
            matched_subj += 1
        else:
            unmatched.append(('subjective', title, qh))
    else:
        m = accepted.get(qh) or accepted.get(tlow)
        if not m:
            for k, v in accepted.items():
                if k in tlow or tlow in k:
                    m = v
                    break
        if m:
            matched_ref += 1
        else:
            unmatched.append((u['type'], title, qh))

print(f'Matched ref playgrounds: {matched_ref}/33')
print(f'Matched subjective: {matched_subj}/8')
print(f'Unmatched ({len(unmatched)}):')
for x in unmatched:
    print(' ', x)
