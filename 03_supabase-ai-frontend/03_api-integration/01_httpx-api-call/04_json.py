#04_json.py
#https://jsonplaceholder.typicode.com/
#post 정보를 가져와 출력
#userID,title, body

import httpx  # FastAPI 같은 백엔드 API에 HTTP 요청을 보내기 위해 httpx 클라이언트를 가져옵니다.
API_URL = "https://jsonplaceholder.typicode.com/posts"

response = httpx.get(API_URL, timeout=5.0)  # GET 요청을 보내고 응답 객체를 response 변수에 저장합니다.

if response.status_code == 200:
    result = response.json()
    for data in result:
        print(f"{data["userId"]}, {data["title"]}")