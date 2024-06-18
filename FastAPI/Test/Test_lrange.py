import json
import os
from langchain_community.utilities.redis import get_client
from dotenv import load_dotenv

load_dotenv()
redis_client = get_client(redis_url=os.environ.get("REDIS_URL"))

session_id="test_02"
item = redis_client.lrange(f"message_store:{session_id}",0,-1)
# for i in item:
#     print(i)
# # item = redis_client.lrange(f"message_store:{session_id}",0,0)

# if item:
#     # 바이트 문자열을 JSON 디코딩
#     print(json.loads(item[0].decode('utf-8')).get("data", {}).get("content", ""))

result = []

for i in item:
    type = json.loads(i.decode('utf-8')).get("type","") 
    type = type if type=='human' else 'ai'
    content = json.loads(i.decode('utf-8')).get("data",{}).get("content","")

    result.append({
        "type": type,
        "content": content
    })

print(result)
