import requests

TOKEN1 = "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJsb2dpblR5cGUiOiJsb2dpbiIsImxvZ2luSWQiOiIzMjc5ZTE5MS1mYmE4LTQwZWYtOWNkZi0yODk3NzYzZTgyODIiLCJyblN0ciI6ImxmZVJ2b2FpMVNPeExsQ0E2dlFLTVhoUHRVbFN1YUZsIn0.7oLH0S5pfUsI5M-RnHMv8sm3aewOlPzy5OT6TG6wlgU"

url = "http://testapi-new.battlexpert.com/game-app/diamond777/spin"

headers = {
    "Authorization": f"Bearer {TOKEN1}",
    "User-Agent": "Apifox/1.0.0 (https://apifox.com)",
    "Content-Type": "application/json",
    "Accept": "*/*",
    "Cache-Control": "no-cache",
    "Host": "testapi-new.battlexpert.com",
    "Connection": "keep-alive",
}

params = {
    "pkg": "com.battlexperts.solitairefree",
    "ver": "2.8.7",
    "multiplier": "1",
    "lang": "zh",
    "lng": "-86.300568",
    "lat": "32.377716",
    "model": "iPhone16,2",
    "os": "ios",
    "tz": "Asia/Shanghai",
    "debug": "true",
    "adid": "",
    "jbf": "",
    "expInfo": "",
    "bet": "20000000",
 #   "icons": "Diamond#Bell#Diamond",
}

for i in range(1, 1001):
    print(f"=== 第 {i} 次请求 ===")
    response = requests.post(url, headers=headers, params=params)
    print(response.text)
    print()
