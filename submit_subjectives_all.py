import os
import urllib.request, json, time

TOKEN = os.environ.get("NEWTON_TOKEN", "")
HEADERS = {
    'Authorization': f'Bearer {TOKEN}',
    'User-Agent': 'Mozilla/5.0',
    'Content-Type': 'application/json'
}

# 1. Submit the 6 questions in AP - D (aq4udqtl9m23)
with open('subjective_aq4_answers.json') as f:
    aq4_answers = json.load(f)

asg_h = 'aq4udqtl9m23'
print("=== Submitting AP - D Subjectives ===")
for qh, ans in aq4_answers.items():
    det_url = f'https://my.newtonschool.co/api/v1/course/h/clbqs5nn2v57/assignment/h/{asg_h}/question/h/{qh}/details/'
    try:
        with urllib.request.urlopen(urllib.request.Request(det_url, headers=HEADERS)) as resp:
            d = json.load(resp)
            pgh = d.get('hash')
        
        patch_url = f'https://my.newtonschool.co/api/v1/playground/subjective/h/{pgh}/'
        payload = json.dumps({'text_field': ans}).encode('utf-8')
        req = urllib.request.Request(patch_url, data=payload, headers=HEADERS, method='PATCH')
        with urllib.request.urlopen(req) as resp:
            res = json.load(resp)
            qmap = res.get('assignment_course_user_question_mapping', {})
            print(f"Submitted {qh} ({pgh}) -> completed: {qmap.get('completed')}")
    except Exception as e:
        print(f"Error {qh}: {e}")
    time.sleep(1)

# 2. Submit the 8 questions in AP Lab 2 - D (1pc28ht09sbx)
with open('subjective_event_loop_answers.json') as f:
    lab_answers = json.load(f)

lab_asg_h = '1pc28ht09sbx'
print("\n=== Submitting AP Lab 2 - D Subjectives ===")
for qh, ans in lab_answers.items():
    det_url = f'https://my.newtonschool.co/api/v1/course/h/xvm61g7z7ayt/assignment/h/{lab_asg_h}/question/h/{qh}/details/'
    try:
        with urllib.request.urlopen(urllib.request.Request(det_url, headers=HEADERS)) as resp:
            d = json.load(resp)
            pgh = d.get('hash')
        
        patch_url = f'https://my.newtonschool.co/api/v1/playground/subjective/h/{pgh}/'
        payload = json.dumps({'text_field': ans}).encode('utf-8')
        req = urllib.request.Request(patch_url, data=payload, headers=HEADERS, method='PATCH')
        with urllib.request.urlopen(req) as resp:
            res = json.load(resp)
            qmap = res.get('assignment_course_user_question_mapping', {})
            print(f"Submitted {qh} ({pgh}) -> completed: {qmap.get('completed')}")
    except Exception as e:
        print(f"Error {qh}: {e}")
    time.sleep(1)

