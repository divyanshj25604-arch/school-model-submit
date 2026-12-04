import os
import urllib.request, json, urllib.parse

upstreams = [
    ("Fallback Page Router", 433877, os.environ.get("GITLAB_TOKEN", ""), "xcd4t2nfzmvg"),
    ("Middleware for Query-Based User Validation", 173101, os.environ.get("GITLAB_TOKEN", ""), "qnl0exjn8fa8"),
    ("Middleware: express.json()", 172990, os.environ.get("GITLAB_TOKEN", ""), "crmve4ejzd6r")
]

for name, gl_id, token, pgh in upstreams:
    print(f"\n==================== {name} ({pgh}) ====================")
    tree_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/tree?recursive=true'
    with urllib.request.urlopen(urllib.request.Request(tree_url, headers={'PRIVATE-TOKEN': token})) as resp:
        tree = json.load(resp)
    print("Files:", [f['path'] for f in tree])
    for f in tree:
        if f['path'].endswith('.js') or f['path'].endswith('.md'):
            fpath_encoded = urllib.parse.quote(f['path'], safe='')
            raw_url = f'https://gitlab.newtonschool.co/api/v4/projects/{gl_id}/repository/files/{fpath_encoded}/raw?ref=main'
            with urllib.request.urlopen(urllib.request.Request(raw_url, headers={'PRIVATE-TOKEN': token})) as r_resp:
                print(f"--- {f['path']} ---")
                print(r_resp.read().decode())
