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
- Generate a recommendation.