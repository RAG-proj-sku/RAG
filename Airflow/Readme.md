# Have to add enviroment variables.
## AIRFLOW_UID
```yaml
#in Airflow root dir
echo "AIRFLOW_UID=$(id -u)" >> .env
#append UID
```
## OPENAI_API_KEY
```yaml
OPENAI_API_KEY="Your API Key"
Model_name = "gpt-3.5-turbo"
```
## PGVECTOR_VALUES
```yaml
PGVECTOR_USERNAME="id value"
PGVECTOR_PASSWORD="pw value"
PGVECTOR_DATABASE="db value"
```

24.05.22<br>
pgvec 추가, requirmnets.txt를 이용한 이미지 생성