import json
import os
from langchain_community.utilities.redis import get_client
from dotenv import load_dotenv
from langchain_core.messages import HumanMessage, AIMessage, BaseMessage, message_to_dict

load_dotenv()
redis_client = get_client(redis_url=os.environ.get("REDIS_URL"))

def save_message_to_redis(session_id, message:BaseMessage):
    entry = {
        "type": message.type,
        "data":{
            "content": message.content
        }
    }
    redis_client.lpush(f"message_store:{session_id}", json.dumps(entry))

# 사용자 입력 및 시스템 응답 예제
session_id = "test_02"  # 세션 ID 예제
user_input = HumanMessage(content="a=1")
ai_response = AIMessage(content="a=1입니다.")


# save_message_to_redis(session_id,user_input)
# save_message_to_redis(session_id,ai_response)

test=[["a=1","a=1입니다."],["b=2","b=2입니다."],["c=3","c=3입니다."],["x=1","x=1입니다."]]
for h,i in test:
    save_message_to_redis(session_id,HumanMessage(content=h))
    save_message_to_redis(session_id,AIMessage(content=i))
