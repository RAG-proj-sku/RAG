import asyncio
from langchain_core.messages import AIMessage

from async_and_generate.generate_recomm_text import add_message

async def async_normal_string(string: str, session_id, redis_client):
    session_id = f"message_store:{session_id}"
    for chunk in string:
        await asyncio.sleep(0.02)
        await add_message(redis_client, session_id, AIMessage(content=chunk))
        print(chunk, end="", flush=True)
        yield chunk
    yield "\n"
    await add_message(redis_client, session_id, AIMessage(content="\n"))