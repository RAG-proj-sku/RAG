from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_openai import ChatOpenAI
from langchain.chains import ConversationChain
from langchain.memory import ConversationBufferMemory, ConversationBufferWindowMemory
from langchain_community.chat_message_histories import RedisChatMessageHistory

import os
from dotenv import load_dotenv
load_dotenv()

def clear_session(session_id):
    RedisChatMessageHistory(session_id, url=REDIS_URL).clear()

llm = ChatOpenAI(model=os.environ.get("Model_name"), temperature=0.0)
REDIS_URL = os.environ.get('REDIS_URL')

template = ChatPromptTemplate.from_messages(
    [
        ("system", "You're a trustworthy AI assistant. Answer the question below. \
                    If your don't know, just say you don't know it."),
        MessagesPlaceholder(variable_name="history",),
        ("human", "{question}"),
    ]
)
chain = template | llm
chain_with_history = RunnableWithMessageHistory(
    chain,
    lambda session_id: RedisChatMessageHistory(session_id, url=REDIS_URL),
    input_messages_key="question",
    history_messages_key="history",
)

question = "x의 초기값은?"
print(chain_with_history.invoke(
    {"question":question},
    {"configurable":{"session_id":"test_01"}}).content
)

# clear_session("test_01")