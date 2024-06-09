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

24.05.27<br>
Test conn with pgvec <br><br>
24.05.31<br>
축제 추천 langchain<br>
>Use prompt with langchain.
- Get coord of location with langchain using prompt.<br>
- Determine if a question is related to a festival.<br>
- Extracting the info we need with langchain using prompt.<br>
- Generate a recommendation.<br>

24.06.04<br>
Test_chat_history - 채팅 내역을 limit.

24.06.09<br>
redis를 이용하여 history 구현<br>
축제에 대한 추천 함수의 history 단순화<br>
스트리밍 방식으로 변경<br>