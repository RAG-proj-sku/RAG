# RAG

>Running FastAPI with uvicorn.<br>
FastAPI call Langchain with async and Langchain send chunk with streaming method.


.ENV
-
```yaml
OPENAI_API_KEY="API_KEY"
Model_name = "gpt-3.5-turbo" of "gpt-4o"
DB_HOST = "DB_host"
DB_PORT = "PORT"
DB_NAME = 'DB_NAME'
DB_USER = 'DB_ID'
DB_PASSWORD = 'DB_PW'
REDIS_URL = 'REDIS_URL'

#test
#NGROK_AUTH_TOKEN="NGROK_TOKEN"
```

수정사항
-
24.06.11<br>
RAG를 root폴더 사용.<br>
FastAPI와 Langchain을 모듈로 사용.<br>
하위 모듈을 참조할때 모듈을 못 읽는 오류-->sys.path추가<br>
하위 폴더의 가상환경을 root폴더의 환경으로 통일<br>
root에 requirements.txt를 만들고 하위 폴더의 요구사항을 가리킴.<br>
root 실행환경에서 환경변수를 가져오기 때문에 하위 모듈에서 제거.

24.06.21<br>
마무리 작업
- fastapi를 구동하는 환경이 windows이기 때문에, gunicorn이 아니라 uvicorn으로 결정.
- uvicorn으로 fastapi를 구동함. -> worker를 8로 설정 (현재 컴퓨터 기준 -w 16의 경우 vscode가 OOM뜸)