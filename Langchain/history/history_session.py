from langchain_community.chat_message_histories import RedisChatMessageHistory
import os

def clear_session(session_id):
    RedisChatMessageHistory(session_id, url=os.environ.get("REDIS_URL")).clear()