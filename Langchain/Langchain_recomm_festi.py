import asyncio
import json
import re
import time

from langchain_core.messages import ChatMessage, SystemMessage, HumanMessage
from langchain_core.prompts import PromptTemplate, MessagesPlaceholder, ChatPromptTemplate
from langchain_openai import ChatOpenAI

from async_and_generate.async_string import async_normal_string
from history.history_session import Message_history_with_logger
from history.limit_history import limit_history
from redis_.redis_client import client
from redis_.save_message import read_and_save
from Prompt.prompt_data import check_recommend_prompt, extract_list_from_question, trans_question, \
    tran_question_addition
from async_and_generate.generate_recomm_text import generate_text
from pgvec.conn import conn
from llm_openai.create_sql_new import create_sql

import os
from dotenv import load_dotenv
load_dotenv()
REDIS_URL = os.environ.get('REDIS_URL')

async def save_question(redis_client,session_id,question):
    redis_client.lpush(f"message_store:{session_id}", json.dumps({"type": "human", "data": {"content": question}}))

async def execute_sql(cur, sql):
    cur.execute(sql)
    return cur.fetchall()

async def langchain(question, session_id,count=0,checked_message=False):
    redis_client = client(REDIS_URL)
    llm = ChatOpenAI(model=os.environ.get("Model_name"))
    await read_and_save(session_id, redis_client)
    check='No'
    if not checked_message:
        check_recom = PromptTemplate(template=check_recommend_prompt(),
                                     input_variables=["question"]).format(question=question)
        check = llm.invoke(check_recom).content
    print(check)
    if checked_message or check == 'Yes' and count<2:
        print(question)
        prompt = PromptTemplate(template=extract_list_from_question(),
                                input_variables=["question"]).format(question=question)
        prompt_res = [item.strip() for item in llm.invoke(prompt).content[1:-1].split(",")]
        print(prompt_res)
        sql = create_sql(prompt_res)
        if sql==False:
            async for con in async_normal_string("에러가 발생했습니다. 질문을 다시 입력하세요.", session_id, redis_client):
                yield con
            await read_and_save(session_id, redis_client)
            return
        prompt_res[5] = 0 if prompt_res[5]=='X' else int(prompt_res[5])
        prompt_res[6] = 5 if prompt_res[6]=='X' else int(prompt_res[6])
        cur = conn().cursor()
        """
        sql = [First_sql, Second_sql]
        Frist_sql => If have subject keyword, execute First_sql first.
        When dont have any rows with excute First_sql, do Second_sql
        1차 쿼리의 결과가 없으면 없다고 출력하고, 2차 쿼리를 돌린다.
        """
        flag = False
        if prompt_res[2] != 'X':
            cur.execute(sql[0])
            rows = cur.fetchall()
            if (prompt_res[5])>len(rows):
                await save_question(redis_client,session_id,question)
                async for con in async_normal_string(f"요청값[{prompt_res[5]}]이 검색 결과인 {len(rows)}보다 큽니다. 질문을 수정해 주세요.\n", session_id, redis_client):
                    yield con
                return

            if len(rows) == 0:
                async for con in async_normal_string("키워드 검색 결과가 없습니다. 유사도 검색을 진행합니다.\n", session_id, redis_client):
                    yield con
                flag = True
            else:
                prompt_res[6]=prompt_res[6] if int(prompt_res[5]) + int(prompt_res[6]) <= len(rows) else max(len(rows)-int(prompt_res[5]),1)
                async for con in async_normal_string(f'키워드 검색 결과가 {len(rows)}개 있습니다. ' + (f'{prompt_res[5]+1}번부터 'if prompt_res[5] != 0 else "") +
                                        f'{prompt_res[6]}개의 검색 결과를 출력합니다.\n', session_id, redis_client):
                    yield con
                async for con in generate_text(llm, question, rows, redis_client, session_id, start=prompt_res[5], limit=prompt_res[6]):
                    yield con
                await read_and_save(session_id, redis_client)

        if prompt_res[2] == 'X' or flag:
            cur.execute(sql[1])
            rows = cur.fetchall()
            if (prompt_res[5])>len(rows):
                await save_question(redis_client,session_id,question)
                async for con in async_normal_string(f"요청값[{prompt_res[5]}]이 검색 결과인 {len(rows)}보다 큽니다. 질문을 수정해 주세요.\n", session_id, redis_client):
                    yield con
                return

            if not rows:
                async for con in async_normal_string("검색된 결과가 없습니다. 다른 질문을 요청하세요.\n", session_id, redis_client):
                    yield con
            else:
                prompt_res[6]=prompt_res[6] if int(prompt_res[5]) + int(prompt_res[6]) <= len(rows) else max(len(rows)-int(prompt_res[5]),1)
                async for con in async_normal_string(f'총 검색된 결과가 {len(rows)}개 있습니다. ' + (f'{prompt_res[5]+1}번부터 'if prompt_res[5] != 0 else "") +
                                                    f'{prompt_res[6]}개의 검색 결과를 출력합니다.\n', session_id, redis_client):
                    yield con
                async for con in generate_text(llm, question, rows, redis_client, session_id, start=prompt_res[5], limit=prompt_res[6]):
                    yield con
                await read_and_save(session_id, redis_client)
    else:
        history = []
        question_history = []
        for i in limit_history(session_id, REDIS_URL, 5).messages:
            history.append(ChatMessage(role=('user' if i.type=='human' else 'assistant'), content=i.content))
            if i.type == 'human':
                question_history.insert(0, i.content)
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
        flag = False
        if res[:3]=='Yes' and count<2:
            prompt =  """
            You are given a list of questions. Determine if each question is related to a festival, event, or celebration.
            Even if the question includes specific timing or conditions, confirm if it is related to a festival, event, or celebration.
            Go through the questions one by one from the beginning. If you find a question related to a festival, event, or celebration, output that question. If there are multiple such questions, output the first one.
            If none of the questions are related to a festival, event, or celebration, output 'No'.
            Only output the result without any explanation or extra text.
            ###
            Questions: {questions}
            """
            formatted_prompt = PromptTemplate(template=prompt, input_variables=["questions"]).format(questions=question_history)
            check = llm.invoke(formatted_prompt).content
            if check !='No':
                question = check + f"[{question}]"
                flag = True
            if flag:
                prompt = PromptTemplate(template=trans_question(),
                                        input_variables=["question"]).format(question=question)
                question=llm.invoke(prompt).content
                # def adjust_numbers_in_question(question):
                #     numbers = list(map(int, re.findall(r'\d+', question)))
                #     if len(numbers) == 3:
                #         first_number = numbers[0] + numbers[1]
                #         second_number = numbers[-1]
                #     else:
                #         first_number = numbers[2]
                #         second_number = numbers[3]
                #     new_question = re.sub(r'(\d+번부터 \d+개)', f'{first_number}번부터 {second_number}개', question)
                #     return new_question[:new_question.find('[')]
                # question = adjust_numbers_in_question(question)
                prompt = PromptTemplate(template=tran_question_addition(),
                                        input_variables=["question"]).format(question=question)
                question = llm.invoke(prompt).content
                async for i in langchain(question,session_id,count+1,True):
                    yield i
        if res=='No' or count>=2 or not flag:
            template = ChatPromptTemplate.from_messages(
                [
                    ("system",
                     "You're a trustworthy AI assistant. Answer the question below. If your don't know, just say you don't know it."),
                    MessagesPlaceholder(variable_name="history"),
                    ("human", "{question}"),
                ]
            )
            chain = template | llm
            chain_with_history = Message_history_with_logger(chain,REDIS_URL)
            async for r in chain_with_history.astream({"question": question}, {"configurable": {"session_id": session_id}}):
                print(r.content,end="",flush=True)
                yield r.content

async def test_normal_string():
    async for chunk in async_normal_string("test", "test", client(REDIS_URL)):
        pass

async def test():
    question = "1개 더"
    session_id = "test_chat"
    async for result in langchain(question, session_id):
        pass

if __name__ == "__main__":
    asyncio.run(test())