from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_openai import ChatOpenAI

from history.limit_history import limit_history
from history.history_session import clear_session
import os
from dotenv import load_dotenv
load_dotenv()

llm = ChatOpenAI(model=os.environ.get("Model_name"), temperature=0.0)
REDIS_URL = os.environ.get('REDIS_URL')

template = ChatPromptTemplate.from_messages(
    [
        ("system", "You're a trustworthy AI assistant. Answer the question below. \
                    If your don't know, just say you don't know it."),
        MessagesPlaceholder(variable_name="history"),
        ("human", "{question}"),
    ]
)

chain = template | llm
chain_with_history = RunnableWithMessageHistory(
    chain,
    lambda session_id: limit_history(session_id, url=REDIS_URL, limit=5),
    input_messages_key="question",
    history_messages_key="history",
)
session_id = "test_02"
question = "c는 뭐야?"
print(chain_with_history.invoke(
    {"question": question},
    {"configurable": {"session_id": session_id}}).content
)
# clear_session("test_01")