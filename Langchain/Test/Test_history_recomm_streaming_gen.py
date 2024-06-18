import json

from langchain_core.messages import BaseMessage, AIMessage
from langchain_core.prompts import PromptTemplate

from Prompt.prompt_data import recommend_event_prompt

"""
축제에 관한 데이터를 생성할 때는, history를 배제하고 생성.
"""


async def add_message(redis_client, session_id, message: BaseMessage):
    message_data = {
        "type": message.type,
        "content": message.content
    }
    redis_client.xadd(f'{session_id}_xadd', message_data)


async def generate_text(llm, question, rows, redis_client, session_id, start=0, limit=5):
    session_id = f"message_store:{session_id}"
    entry = {
        "type": 'human',
        "data": {
            "content": question
        }
    }
    item = redis_client.lrange(session_id, 0, 0)
    if not item or (item and json.loads(item[0].decode('utf-8')).get("data", {}).get("content", "") != question):
        redis_client.lpush(session_id, json.dumps(entry))

    start = start-1 if start!=0 else 0
    for num, r in enumerate(rows[start:start+limit], start=start):
        event_details = {
            "event_name": r[0],
            "description": r[1],
            "location": r[2],
            "start_date": r[3],
            "end_date": r[4],
            "contact": r[5],
            "website": r[6],
            "address": r[7],
            "num": num+1
        }
        prompt = PromptTemplate(
            template=recommend_event_prompt(),
            input_variables=["event_name", "description", "location", "start_date", "end_date",
                             "contact", "website", "address", "num"]
        )
        formatted_prompt = prompt.format(**event_details)

        async for s in llm.astream(formatted_prompt):
            print(s.content, end="", flush=True)
            await add_message(redis_client, session_id, AIMessage(content=s.content))
            yield s.content
        print("\n")
        yield "\n"
        await add_message(redis_client, session_id, AIMessage(content="\n"))