import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {'Authorization': f'Bearer {TOKEN}', 'User-Agent': 'Mozilla/5.0'}

pghs = ['l9e6a1k7novm', 'lgd7wzt5go3x']

for pgh in pghs:
    print(f"Triggering build for {pgh}...")
    patch_url = f"https://my.newtonschool.co/api/v1/playground/project/h/{pgh}/?create_and_run_build=true"
    req_p = urllib.request.Request(patch_url, data=b"{}", headers={'Authorization': f'Bearer {TOKEN}', 'Content-Type': 'application/json', 'User-Agent': 'Mozilla/5.0'}, method='PATCH')
    try:
        with urllib.request.urlopen(req_p):
            print(f"Triggered {pgh}!")
    except Exception as e:
        print(f"Error {pgh}: {e}")
    time.sleep(1)

