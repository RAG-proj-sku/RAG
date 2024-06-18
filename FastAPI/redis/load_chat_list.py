import json
import os

from Langchain.redis_.redis_client import client

def load_chat_list(sender):
    redis_client = client(os.environ.get("REDIS_URL"))
    item = redis_client.lrange(f"message_store:{sender}",0,-1)
    result = []
    
    if item==[]:
        return [{"createTime":"no-chat","message":"새로운 채팅을 생성하세요"}]
    else:
        for i in item:
            createTime = json.loads(i.decode('utf-8')).get("createTime","") 
            message = json.loads(i.decode('utf-8')).get("message","")

            result.append({
                "createTime": createTime,
                "message": message
            })
        return result