from langchain_core.messages import ChatMessage, SystemMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder, PromptTemplate
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_openai import ChatOpenAI

from Prompt.prompt_data import extract_list_from_question, trans_question, tran_question_addition
from history.limit_history import limit_history
import os
from dotenv import load_dotenv
load_dotenv()

llm = ChatOpenAI(model=os.environ.get("Model_name"), temperature=0.0)
REDIS_URL = os.environ.get('REDIS_URL')
session_id = "test_chat"
question = "저녁"
history = []
question_history=[]
for i in limit_history(session_id, REDIS_URL, 5).messages:
    history.append(ChatMessage(role=('user' if i.type=='human' else 'assistant'), content=i.content))
    if i.type=='human':
        question_history.insert(0,i.content)
template = ChatPromptTemplate.from_messages(
    [
        SystemMessage(
            content="I will provide the chat history, and if the current question is asking for additional count based on the previous chat history, output 'Yes'. Otherwise, output 'No'."),
    ] + history + [
        HumanMessage(content=question),
    ]
)
res = llm.invoke(template.messages).content
print(res)
if res=='Yes':
    question=question_history[0]+f"[{question}]"
    print(question)
    prompt = PromptTemplate(template=trans_question(),
                            input_variables=["question"]).format(question=question)
    question = llm.invoke(prompt).content
    print(question)
    prompt = PromptTemplate(template=tran_question_addition(),
                            input_variables=["question"]).format(question=question)
    question = llm.invoke(prompt).content
    print(question)
# question = "c는 뭐야?"
# print(chain_with_history.invoke(
#     {"question": question},
#     {"configurable": {"session_id": session_id}}).content
# )
# clear_session("test_01")