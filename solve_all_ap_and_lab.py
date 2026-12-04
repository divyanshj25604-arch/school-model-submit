import os
import urllib.request, json, time, re

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}

# Load our solutions
with open("ap_solutions_by_qid.json") as f:
    sols_by_qid = json.load(f)

with open("ap_solutions_by_title.json") as f:
    sols_by_title = json.load(f)

with open("ap_exhaustive_solutions.json") as f:
    exhaustive_sols = json.load(f)

# Combine solutions lookup
def find_solution(qh, title):
    if qh in sols_by_qid:
        return sols_by_qid[qh]['files']
    t_clean = title.strip().lower()
    if t_clean in sols_by_title:
        return sols_by_title[t_clean]['files']
    if title.strip() in exhaustive_sols:
        return exhaustive_sols[title.strip()]
    # partial matching
    for k, v in exhaustive_sols.items():
        if k.lower() in t_clean or t_clean in k.lower():
            return v
    return None

def solve_course(cid, name):
    print(f"\n==================== Solving {name} ({cid}) ====================")
    with open(f"unsolved_{cid}.json") as f:
        unsolved = json.load(f)

    solved_count = 0
    for i, u in enumerate(unsolved):
        qh = u['q_hash']
        title = u['q_title'].strip()
        asg_h = u['asg_hash']

        files_to_commit = find_solution(qh, title)
        if not files_to_commit:
            print(f"[{i+1}/{len(unsolved)}] No solution for {title} ({qh})")
            continue

        # Get playground hash
        url = f"https://my.newtonschool.co/api/v1/course/h/{cid}/assignment/h/{asg_h}/question/h/{qh}/details/"
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
                d = json.load(resp)
                pgh = d.get('hash')
                q_type = d.get('type')
        except Exception as e:
            print(f"[{i+1}/{len(unsolved)}] Error getting details {title}: {e}")
            continue

        if not pgh:
            print(f"[{i+1}/{len(unsolved)}] No pgh for {title}")
            continue

        print(f"\n[{i+1}/{len(unsolved)}] Processing {title} ({pgh}, type: {q_type})...")

        if q_type == 'newton-box':
            # Project playground
            try:
                pg_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
                with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp:
                    pg = json.loads(resp.read().decode())
                    gl_id = pg.get('git_lab_project_id')
                    gl_token = pg.get('access_token')

                # Fetch repo tree to see what files exist
                tree_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/tree?recursive=true'
                req_t = urllib.request.Request(tree_url, headers={'PRIVATE-TOKEN': gl_token})
                with urllib.request.urlopen(req_t) as resp_t:
                    existing_files = [f.get("path") for f in json.loads(resp_t.read().decode())]

                actions = []
                for fpath, content in files_to_commit.items():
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
                req_p = urllib.request.Request(patch_url, data=b'{}', headers={'Authorization': f'Bearer {NS_TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method='PATCH')
                with urllib.request.urlopen(req_p):
                    pass

                print(f"Committed and triggered {title}!")
                solved_count += 1
            except Exception as e:
                print(f"Error submitting project {title}: {e}")
        elif q_type == 'code':
            # Coding playground (e.g. single file/language)
            try:
                # get language id
                code = list(files_to_commit.values())[0]
                lid = d.get('language_id') or 2004 # default or detected
                url_c = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/?run_hidden_test_cases=true"
                payload = json.dumps({"source_code": code, "language_id": lid}).encode()
                req_patch = urllib.request.Request(url_c, headers={'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0', 'Content-Type': 'application/json'}, data=payload, method="PATCH")
                with urllib.request.urlopen(req_patch):
                    print(f"Submitted code for {title}!")
                    solved_count += 1
            except Exception as e:
                print(f"Error submitting code {title}: {e}")

        time.sleep(1)

    print(f"Finished {name}! Triggered {solved_count} solutions.")

solve_course("xvm61g7z7ayt", "AP Lab 2 - D")
solve_course("clbqs5nn2v57", "AP - D")

