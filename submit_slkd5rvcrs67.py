import os
import json
import time
import urllib.request
import urllib.error

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {
    'Authorization': f'Bearer {TOKEN}',
    'User-Agent': 'Mozilla/5.0',
    'Content-Type': 'application/json',
}

def request_with_retry(url, data=None, headers=None, method='GET', retries=4):
    hdrs = headers or HEADERS
    for attempt in range(retries):
        try:
            req = urllib.request.Request(url, data=data, headers=hdrs, method=method)
            with urllib.request.urlopen(req, timeout=30) as resp:
                raw = resp.read().decode('utf-8')
                return json.loads(raw) if raw else {}
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < retries - 1:
                wait = 2 ** (attempt + 1)
                print(f'  [429] Rate limited on {url}, sleeping {wait}s...')
                time.sleep(wait)
                continue
            raise

def main():
    with open('unsolved_slkd5rvcrs67.json') as f:
        unsolved = json.load(f)
    with open('subjective_event_loop_answers.json') as f:
        subj_answers = json.load(f)
    with open('ap_exhaustive_v2.json') as f:
        sols = json.load(f)

    sols_low = {k.lower(): v for k, v in sols.items()}

    # 1. Submit subjective questions
    subj_ok = 0
    for u in unsolved:
        if u['type'] != 'subjective':
            continue
        qh = u['question_hash']
        pgh = u['pgh']
        title = u['question_title']
        ans = subj_answers.get(qh)
        if not ans:
            print(f'[SUBJ SKIP] No answer for {title} ({qh})')
            continue
        patch_url = f'https://my.newtonschool.co/api/v1/playground/subjective/h/{pgh}/'
        payload = json.dumps({'text_field': ans}).encode('utf-8')
        try:
            res = request_with_retry(patch_url, data=payload, method='PATCH')
            qmap = res.get('assignment_course_user_question_mapping') or {}
            print(f"[SUBJ OK] {title} ({pgh}) -> completed={qmap.get('completed')} pts={qmap.get('points')}")
            subj_ok += 1
        except Exception as e:
            print(f'[SUBJ ERR] {title} ({pgh}): {e}')
        time.sleep(0.9)

    print(f'\nSubjectives submitted: {subj_ok}/8\n')

    # 2. Submit newton-box questions
    nb_list = [u for u in unsolved if u['type'] == 'newton-box']
    nb_triggered = 0
    for idx, u in enumerate(nb_list):
        qh = u['question_hash']
        pgh = u['pgh']
        title = u['question_title'].strip()
        sol = sols.get(qh) or sols_low.get(title.lower())
        if not sol:
            print(f'[{idx+1}/{len(nb_list)}] SKIP (no sol): {title} ({qh})')
            continue

        files = sol.get('files', {})
        if not files:
            print(f'[{idx+1}/{len(nb_list)}] SKIP (empty files): {title}')
            continue

        try:
            pg_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/'
            pg = request_with_retry(pg_url)
            qmap = pg.get('assignment_course_user_question_mapping') or {}
            if qmap.get('all_test_case_passed'):
                print(f'[{idx+1}/{len(nb_list)}] ALREADY PASSED: {title} ({pgh})')
                nb_triggered += 1
                continue

            gl_id = pg.get('git_lab_project_id')
            gl_tok = pg.get('access_token')
            if not gl_id or not gl_tok:
                print(f'[{idx+1}/{len(nb_list)}] NO GITLAB INFO: {title} ({pgh})')
                continue

            tree_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/tree?recursive=true&per_page=100'
            tree = request_with_retry(tree_url, headers={'PRIVATE-TOKEN': gl_tok})
            existing = {item['path'] for item in tree if item.get('type') == 'blob'}

            actions = []
            for fpath, content in files.items():
                actions.append({
                    'action': 'update' if fpath in existing else 'create',
                    'file_path': fpath,
                    'content': content,
                })

            commit_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/commits'
            commit_payload = json.dumps({
                'branch': 'main',
                'commit_message': f'Solve {title}',
                'actions': actions,
            }).encode('utf-8')
            try:
                request_with_retry(
                    commit_url,
                    data=commit_payload,
                    headers={'PRIVATE-TOKEN': gl_tok, 'Content-Type': 'application/json'},
                    method='POST',
                )
            except urllib.error.HTTPError as ce:
                err_body = ce.read().decode('utf-8', errors='ignore')
                print(f'  [WARN] Commit HTTP {ce.code} for {title}: {err_body[:150]}')

            # Trigger build
            build_url = f'https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true'
            request_with_retry(build_url, data=b'{}', method='PATCH')
            print(f'[{idx+1}/{len(nb_list)}] TRIGGERED: {title} ({pgh}) [{len(actions)} files]')
            nb_triggered += 1
        except Exception as e:
            print(f'[{idx+1}/{len(nb_list)}] ERROR {title} ({pgh}): {e}')
        time.sleep(0.9)

    print(f'\nNewton-box triggered: {nb_triggered}/{len(nb_list)}')

if __name__ == '__main__':
    main()
