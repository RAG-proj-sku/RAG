# Langchain
## OPENAI_API
```yaml
OPENAI_API_KEY="Your API Key"
Model_name = "gpt-3.5-turbo"
```
## PGVECTOR
```yaml
DB_HOST = "HOST"
DB_PORT = "PORT"
DB_NAME = 'DB_NAME'
DB_USER = 'DB_ID'
DB_PASSWORD = 'DB_PW'
```
## Redis
```yaml
REDIS_URL = 'REDIS_URL'
```

### How to use

Run Langchain_recomm_festi.py
with modifi question value. or question = input("__")

수정사항
-
24.05.27<br>
Test conn with pgvec

24.05.31<br>
축제 추천 langchain<br>
>Use prompt with langchain.
- Get coord of location with langchain using prompt.<br>
- Determine if a question is related to a festival.<br>
- Extracting the info we need with langchain using prompt.<br>
- Generate a recommendation.

24.06.04<br>
Test_chat_history - 채팅 내역을 limit.

24.06.09<br>
redis를 이용하여 history 구현<br>
축제에 대한 추천 함수의 history 단순화<br>
스트리밍 방식으로 변경

24.06.11<br>
FastAPI에서 Langchain을 모듈로 사용.<br>
Langchain의 하위 폴더를 모듈로 인식하지 못하는 경우를 위해 __init__을 생성<br>
langchain을 stream방식으로 전달하기 위해 비동기 방식으로 변경<br>
축제 추천의 경우 history는 스트리밍 방식으로 db에 임시 저장 --> main history db에 저장.<br>
이제 Langchain이 직접 환경변수를 가져오지 않음.

24.06.21<br>
마무리 작업
- fastapi를 uvicorn으로 실행 -> 처리가 오래 걸리는 부분을 비동기로 처리하도록 변경(invoke -> ainvoke)
- 현재 폴더의 .env는 사용하지 않음.