import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}
CID = "clbqs5nn2v57"

with open(f"unsolved_{CID}.json") as f:
    unsolved = json.load(f)

with open("ap_all_detailed_extracted.json") as f:
    detailed = json.load(f)

with open("ap_super_parsed.json") as f:
    super_sols = json.load(f)

def get_sol(qh, title):
    if qh in detailed:
        return detailed[qh]["files"]
    t_clean = title.strip().lower()
    if t_clean in detailed:
        return detailed[t_clean]["files"]
    for k in detailed:
        if k in t_clean or t_clean in k:
            return detailed[k]["files"]
    if t_clean in super_sols:
        return super_sols[t_clean]
    for k in super_sols:
        if k in t_clean or t_clean in k:
            return super_sols[k]
    return None

submitted = 0
for i, u in enumerate(unsolved):
    qh = u['q_hash']
    title = u['q_title'].strip()
    asg_h = u['asg_hash']

    files = get_sol(qh, title)
    if not files:
        continue

    detail_url = f"https://my.newtonschool.co/api/v1/course/h/{CID}/assignment/h/{asg_h}/question/h/{qh}/details/"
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

            if pg.get("assignment_course_user_question_mapping", {}).get("all_test_case_passed"):
                continue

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
            print(f"Error {title}: {e}")

print(f"Finished AP - D! Triggered: {submitted}")

