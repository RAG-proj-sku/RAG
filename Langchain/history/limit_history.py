import json
from typing import List

from langchain_community.chat_message_histories import RedisChatMessageHistory
from langchain_core.messages import (
    BaseMessage,
    messages_from_dict,
)
class limit_history(RedisChatMessageHistory):
    """
    Over-ride message property of RedisChatMessageHistory.
    Additional parameter 'limit' to set amount of history.
    Message function
    -> set list of messages with lrange.
    """
    def __init__(self, session_id, url, limit=4):
        super().__init__(session_id, url)
        self.limit = limit

    @property
    def messages(self) -> List[BaseMessage]:
        _items = self.redis_client.lrange(self.key, 0, 2*self.limit-1)
        items = [json.loads(m.decode("utf-8")) for m in _items[::-1]]
        messages = messages_from_dict(items)
        return messages