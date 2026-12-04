import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {"Authorization": f"Bearer {TOKEN}", "User-Agent": "Mozilla/5.0"}
CID = "clbqs5nn2v57"

# Let's inspect a few playgrounds from AP - D
test_qhs = ["tjgkgnq591sq", "ty11qj8516ht", "b5541s60rxi2"]
for qh in test_qhs:
    url = f"https://my.newtonschool.co/api/v1/course/h/{CID}/assignment/h/9zhrkkfkffnh/question/h/{qh}/details/"
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=HEADERS)) as resp:
            d = json.load(resp)
            pgh = d.get('hash')
            pg_url = f"https://my.newtonschool.co/api/v1/playground/project/{pgh}/"
            try:
                with urllib.request.urlopen(urllib.request.Request(pg_url, headers=HEADERS)) as resp_pg:
                    d_pg = json.load(resp_pg)
                    print(f"PROJECT PLAYGROUND {qh} -> {pgh}: files={list(d_pg.keys())}")
            except Exception as e:
                # Try coding playground
                pg_url2 = f"https://my.newtonschool.co/api/v1/playground/coding/h/{pgh}/"
                with urllib.request.urlopen(urllib.request.Request(pg_url2, headers=HEADERS)) as resp_pg2:
                    d_pg2 = json.load(resp_pg2)
                    print(f"CODING PLAYGROUND {qh} -> {pgh}: lang={d_pg2.get('language_id')} ({d_pg2.get('language_text')})")
    except Exception as e:
        print(f"Err {qh}: {e}")

