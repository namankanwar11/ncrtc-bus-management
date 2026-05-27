import urllib.request
import json

req = urllib.request.Request('http://localhost:8000/api/v1/auth/login', data=b'username=vivaan.verma1&password=password123')
res = urllib.request.urlopen(req).read()
token = json.loads(res)['access_token']

req2 = urllib.request.Request('http://localhost:8000/api/v1/scheduling/my-duties', headers={'Authorization': f'Bearer {token}'})
res2 = urllib.request.urlopen(req2).read()
duties = json.loads(res2)
duty_id = duties[0]['id']

req3 = urllib.request.Request('http://localhost:8000/api/v1/scheduling/duties/acknowledge', data=json.dumps({"duty_id": duty_id}).encode('utf-8'), headers={'Authorization': f'Bearer {token}', 'Content-Type': 'application/json'})
try:
    res3 = urllib.request.urlopen(req3).read()
    print("Success:", res3)
except Exception as e:
    print("Error:", e, e.read().decode())
