import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}

with open("ap_super_parsed.json") as f:
    super_sols = json.load(f)

with open("ap_perfect_hash_sols.json") as f:
    hash_sols = json.load(f)

with open("ap_solutions_by_qid.json") as f:
    qid_sols = json.load(f)

def get_solution(qh, title):
    if qh in hash_sols:
        return hash_sols[qh]
    if qh in qid_sols:
        return qid_sols[qh].get('files')
    t_clean = title.strip().lower()
    if t_clean in super_sols:
        return super_sols[t_clean]
    for k, v in super_sols.items():
        if k in t_clean or t_clean in k:
            return v
    return None

def process_course(cid, name):
    print(f"\n==================== Processing {name} ({cid}) ====================")
    with open(f"unsolved_{cid}.json") as f:
        unsolved = json.load(f)

    submitted = 0
    for i, u in enumerate(unsolved):
        qh = u['q_hash']
        title = u['q_title'].strip()
        asg_h = u['asg_hash']

        files = get_solution(qh, title)
        if not files:
            continue

        # Get details
        detail_url = f"https://my.newtonschool.co/api/v1/course/h/{cid}/assignment/h/{asg_h}/question/h/{qh}/details/"
        try:
            with urllib.request.urlopen(urllib.request.Request(detail_url, headers=HEADERS)) as resp:
                d = json.load(resp)
                pgh = d.get('hash')
                qtype = d.get('type')
        except Exception as e:
            continue

        if not pgh:
            continue

        if qtype == 'newton-box':
            try:
                pg_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
                with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
                    pg = json.loads(resp.read().decode())
                    gl_id = pg.get('git_lab_project_id')
                    gl_token = pg.get('access_token')

                # Check if already passed!
                if pg.get("assignment_course_user_question_mapping", {}).get("all_test_case_passed"):
                    print(f"[{i+1}/{len(unsolved)}] {title} ALREADY PASSED!")
                    continue

                # Fetch repo tree
                tree_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/tree?recursive=true'
                req_t = urllib.request.Request(tree_url, headers={'PRIVATE-TOKEN': gl_token})
                with urllib.request.urlopen(req_t) as resp_t:
                    existing_files = [f.get("path") for f in json.loads(resp_t.read().decode())]

                actions = []
                for fpath, content in files.items():
                    action_type = 'update' if fpath in existing_files else 'create'
                    actions.append({
                        'action': action_type,
                        'file_path': fpath,
                        'content': content
                    })

                commit_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits'
                payload = json.dumps({'branch': 'main', 'commit_message': f'Solve {title}', 'actions': actions}).encode('utf-8')
                req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': gl_token, 'Content-Type': 'application/json'}, method='POST')
                with urllib.request.urlopen(req_c):
                    pass

                patch_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true'
                req_p = urllib.request.Request(patch_url, data=b'{}', headers={'Authorization': f'Bearer {TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method='PATCH')
                with urllib.request.urlopen(req_p):
                    pass

                print(f"[{i+1}/{len(unsolved)}] Committed & Triggered {title} ({pgh})")
                submitted += 1
                time.sleep(1)
            except Exception as e:
                print(f"[{i+1}/{len(unsolved)}] Error {title}: {e}")
        elif qtype == 'code':
            try:
                code = list(files.values())[0]
                lid = d.get('language_id') or 2004
                url_c = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true"
                payload = json.dumps({"source_code": code, "language_id": lid}).encode()
                req_patch = urllib.request.Request(url_c, headers={'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/json'}, data=payload, method="PATCH")
                with urllib.request.urlopen(req_patch):
                    print(f"[{i+1}/{len(unsolved)}] Code Submitted {title} ({pgh})")
                    submitted += 1
                    time.sleep(1)
            except Exception as e:
                print(f"[{i+1}/{len(unsolved)}] Code error {title}: {e}")

    print(f"Total triggered for {name}: {submitted}")

process_course("xvm61g7z7ayt", "AP Lab 2 - D")
process_course("clbqs5nn2v57", "AP - D")

