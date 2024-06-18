from langchain_core.prompts import PromptTemplate

from Prompt.prompt_data import extract_list_from_question
from langchain_core.messages import ChatMessage, SystemMessage, HumanMessage
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder, PromptTemplate
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_openai import ChatOpenAI

from Prompt.prompt_data import *
from history.limit_history import limit_history
import os
from dotenv import load_dotenv
load_dotenv()

llm = ChatOpenAI(model=os.environ.get("Model_name"), temperature=0.0)
REDIS_URL = os.environ.get('REDIS_URL')
session_id = "test_chat"

question="컴퓨터 축제 3개[2개 더]"
prompt = PromptTemplate(template=trans_question(),
                        input_variables=["question"]).format(question=question)
question=llm.invoke(prompt).content
print(question)
prompt = PromptTemplate(template=tran_question_addition(),
                        input_variables=["question"]).format(question=question)
question=llm.invoke(prompt).content
print(question)
#
# prompt = PromptTemplate(template=extract_list_from_question(),
#                             input_variables=["question"]).format(question=question)
# prompt_res = [item.strip() for item in llm.invoke(prompt).content[1:-1].split(",")]
# print(prompt_res)