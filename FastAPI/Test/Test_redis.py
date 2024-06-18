import json
import os
from langchain_community.utilities.redis import get_client
from dotenv import load_dotenv

load_dotenv()
redis_client = get_client(redis_url=os.environ.get("REDIS_URL"))

session_id="test"
item = redis_client.lrange(f"message_store:{session_id}",0,-1)

result = []

for i in item:
    date = json.loads(i.decode('utf-8')).get("date","") 
    content = json.loads(i.decode('utf-8')).get("content","")

    result.append({
        "date": date,
        "content": content
    })

print(result)
