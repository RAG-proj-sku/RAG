import json
import os

from Langchain.redis_.redis_client import client

def load_chat_history(userIdTime):
    redis_client = client(os.environ.get("REDIS_URL"))
    item = redis_client.lrange(f"message_store:{userIdTime}",0,-1)
    result = []

    for i in item:
        type = json.loads(i.decode('utf-8')).get("type","") 
        type = type if type=='human' else 'ai'
        content = json.loads(i.decode('utf-8')).get("data",{}).get("content","")

        result.insert(0,{
            "type": type,
            "content": content
        })
    return result