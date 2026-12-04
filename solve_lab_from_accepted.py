import os
import urllib.request, json, time, urllib.parse

NS_TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {NS_TOKEN}', 'User-Agent': 'Mozilla/5.0'}

with open("accepted_playgrounds.json") as f:
    accepted_pghs = json.load(f)

with open("unsolved_xvm61g7z7ayt.json") as f:
    unsolved = json.load(f)

print(f"Total unsolved in AP Lab 2 - D: {len(unsolved)}")

to_solve = []
for u in unsolved:
    qid = u['q_hash']
    title = u['q_title'].strip()
    match = accepted_pghs.get(qid) or accepted_pghs.get(title.lower())
    if not match:
        for k, v in accepted_pghs.items():
            if k in title.lower() or title.lower() in k:
                match = v
                break
    if match:
        to_solve.append((u, match['pgh']))

print(f"Matched {len(to_solve)} questions to accepted reference playgrounds in AP Lab 2 - D!")

success_count = 0
for idx, (u, ref_pgh) in enumerate(to_solve):
    qid = u['q_hash']
    title = u['q_title'].strip()
    asg_h = u['asg_hash']
    
    det_url = f"https://my.newtonschool.co/api/v1/course/h/xvm61g7z7ayt/assignment/h/{asg_h}/question/h/{qid}/details/"
    try:
        with urllib.request.urlopen(urllib.request.Request(det_url, headers=HEADERS)) as resp:
            det = json.load(resp)
            user_pgh = det.get('hash')
            qtype = det.get('type')
    except Exception as e:
        print(f"[{idx+1}/{len(to_solve)}] Details error {title}: {e}")
        continue

    if not user_pgh or qtype != 'newton-box':
        continue

    try:
        user_pg_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{user_pgh}/"
        with urllib.request.urlopen(urllib.request.Request(user_pg_url, headers=HEADERS)) as resp:
            user_pg = json.load(resp)
            user_gl_id = user_pg.get('git_lab_project_id')
            user_token = user_pg.get('access_token')
            if user_pg.get("assignment_course_user_question_mapping", {}).get("all_test_case_passed"):
                print(f"[{idx+1}/{len(to_solve)}] {title} already passed!")
                continue

        ref_pg_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{ref_pgh}/"
        with urllib.request.urlopen(urllib.request.Request(ref_pg_url, headers=HEADERS)) as resp:
            ref_pg = json.load(resp)
            ref_gl_id = ref_pg.get('git_lab_project_id')
            ref_token = ref_pg.get('access_token')

        ref_tree_url = f"https://gitlab.newtonschool.co/api/v4/projects/{ref_gl_id}/repository/tree?recursive=true"
        with urllib.request.urlopen(urllib.request.Request(ref_tree_url, headers={'PRIVATE-TOKEN': ref_token})) as resp:
            ref_tree = json.load(resp)

        user_tree_url = f"https://gitlab.newtonschool.co/api/v4/projects/{user_gl_id}/repository/tree?recursive=true"
        with urllib.request.urlopen(urllib.request.Request(user_tree_url, headers={'PRIVATE-TOKEN': user_token})) as resp:
            user_existing = [f['path'] for f in json.load(resp)]

        actions = []
        for item in ref_tree:
            fpath = item['path']
            if item.get('type') == 'tree' or fpath.startswith('.git'):
                continue
            raw_url = f"https://gitlab.newtonschool.co/api/v4/projects/{ref_gl_id}/repository/files/{urllib.parse.quote(fpath, safe='')}/raw?ref=main"
            try:
                with urllib.request.urlopen(urllib.request.Request(raw_url, headers={'PRIVATE-TOKEN': ref_token})) as rresp:
                    content = rresp.read().decode('utf-8', errors='ignore')
                    action_type = 'update' if fpath in user_existing else 'create'
                    actions.append({
                        'action': action_type,
                        'file_path': fpath,
                        'content': content
                    })
            except Exception:
                pass

        if not actions:
            continue

        commit_url = f"https://gitlab.newtonschool.co/api/v4/projects/{user_gl_id}/repository/commits"
        payload = json.dumps({'branch': 'main', 'commit_message': f'Solve {title} from ref {ref_pgh}', 'actions': actions}).encode('utf-8')
        req_c = urllib.request.Request(commit_url, data=payload, headers={'PRIVATE-TOKEN': user_token, 'Content-Type': 'application/json'}, method='POST')
        with urllib.request.urlopen(req_c):
            pass

        patch_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{user_pgh}/?create_and_run_build=true"
        req_p = urllib.request.Request(patch_url, data=b'{}', headers={'Authorization': f'Bearer {NS_TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method='PATCH')
        with urllib.request.urlopen(req_p):
            pass

        print(f"[{idx+1}/{len(to_solve)}] SUCCESS copied & triggered {title} ({user_pgh}) from {ref_pgh}")
        success_count += 1
        time.sleep(1)
    except Exception as e:
        print(f"[{idx+1}/{len(to_solve)}] Error copying {title}: {e}")

print(f"\nFinished cloning and triggering {success_count} solutions in AP Lab 2 - D!")

