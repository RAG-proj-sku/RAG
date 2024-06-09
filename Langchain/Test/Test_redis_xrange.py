import json
import os
from langchain_community.utilities.redis import get_client
from dotenv import load_dotenv

load_dotenv()
redis_client = get_client(redis_url=os.environ.get("REDIS_URL"))

session_id="test_session_xadd"
item = redis_client.xrange(f"message_store:{session_id}",0,'+')

for i in item:
    content = i[1].get(b'content', b'').decode('utf-8')
    print(content)
print(item[0][1].get(b'type',b'').decode('utf-8'))

# redis_client.delete(f"message_store:{session_id}")