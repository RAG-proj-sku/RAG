from langchain_community.chat_message_histories import RedisChatMessageHistory
import os
from dotenv import load_dotenv
print(RedisChatMessageHistory("test_session",url=os.environ.get("REDIS_URL")).messages)

"""
"event_name": event_details["event_name"],
"description": event_details["description"],
"location": event_details["location"],
"start_date": event_details["start_date"],
"end_date": event_details["end_date"],
"contact": event_details["contact"],
"website": event_details["website"],
"address": event_details["address"],
"num": event_details["num"]
"""