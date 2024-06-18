from langchain_community.chat_message_histories import RedisChatMessageHistory
import os

from langchain_core.runnables.history import RunnableWithMessageHistory

from history.limit_history import limit_history
from redis_.redis_client import client


def clear_session(session_id):
    import json
    redis_client = client(os.environ.get("REDIS_URL"))
    list_id = session_id[:-20]
    date = session_id[-19:]
    message = redis_client.lrange(f"message_store:{session_id}",-1,-1)
    message = json.loads(message[0].decode('utf-8')).get("data", {}).get("content", "")
    data={
    "createTime": date,
    "message": message
    }
    json_str = json.dumps(data, ensure_ascii=True).encode('UTF-8')
    temp = redis_client.lrem(f"message_store:{list_id}",0,json_str)
    
    RedisChatMessageHistory(session_id, url=os.environ.get("REDIS_URL")).clear()

def Message_history_with_logger(chain, redis_url):
    import logging
    logging.getLogger().setLevel(logging.ERROR)
    return RunnableWithMessageHistory(
            chain,
            lambda session_id: limit_history(session_id, url=redis_url, limit=5),
            input_messages_key="question",
            history_messages_key="history",
        )
    """
    https://github.com/langchain-ai/langchain/commit/47ce8d5a576473d6613a4a10161e923db29ffb71#diff-7586f46732e8fe5d465e09b6de20cdbb46dec24fb9625ba1d8e567259d60c428L123-R113
    """