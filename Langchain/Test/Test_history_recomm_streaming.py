import asyncio

from langchain_core.prompts import PromptTemplate, MessagesPlaceholder
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_community.utilities.redis import get_client
from langchain_openai import ChatOpenAI

from Prompt.prompt_data import *
from history.limit_history import limit_history
from Test_history_recomm_streaming_gen import generate_text
from pgvec.conn import conn
from llm_openai.create_sql_new import create_sql
from redis_.redis_client import client

from dotenv import load_dotenv
import os
load_dotenv()

REDIS_URL = os.environ.get('REDIS_URL')
# session_id = "test_session" #세션 아이디는 사용자의 아이디를 받아와서 사용하는 걸로.

# question = input("Question: ")
# question = "국밥 축제"
async def read_and_save(session_id):
    import json
    session_id=f"message_store:{session_id}"

    redis_client=client(REDIS_URL)
    items = redis_client.xrange(f"{session_id}_xadd", 0, '+')
    if not items:
        return

    message = ""
    for item in items:
        message+=item[1].get(b'content', b'').decode('utf-8')

    if len(items)>0:#처음 실행이나 세션 초기화시 필요
        entry = {
            "type": items[0][1].get(b'type',b'').decode('utf-8'),
            "data": {
                "content": message
            }
        }
        redis_client.lpush(session_id,json.dumps(entry))
    redis_client.delete(f"{session_id}_xadd")
async def langchain(question, session_id):
    llm = ChatOpenAI(model=os.environ.get("Model_name"))
    await read_and_save(session_id)
    check_recom = PromptTemplate(template=check_recommend_prompt(),
                                 input_variables=["question"]).format(question=question)
    check = llm.invoke(check_recom).content
    if check == 'Yes':
        ans=""
        prompt = PromptTemplate(template=extract_list_from_question(),
                                input_variables=["question"]).format(question=question)
        prompt_res = [item.strip() for item in llm.invoke(prompt).content[1:-1].split(",")]
        print(prompt_res)
        sql = create_sql(prompt_res)
        cur = conn().cursor()
        #####
        """
        sql = [First_sql, Second_sql]
        Frist_sql => If have subject keyword, execute First_sql first.
        When dont have any rows with excute First_sql, do Second_sql
        1차 쿼리의 결과가 없으면 없다고 출력하고, 2차 쿼리를 돌린다.
        """
        #####
        redis_client = get_client(redis_url=os.environ.get("REDIS_URL"))
        flag = False
        if prompt_res[2] != 'X':
            cur.execute(sql[0])
            rows = cur.fetchall()
            if len(rows) == 0:
                temp="키워드 검색 결과가 없습니다. 유사도 검색을 진행합니다."
                ans+=temp
                print(temp)
                flag = True
            else:
                temp=f'키워드 검색 결과가 {len(rows)}개 있습니다. ' + (f'{len(rows)}' if len(rows) <= 5 else '상위 5') + '개의 검색 결과를 출력합니다.'
                ans+=temp
                print(temp)
                await generate_text(llm, question, rows, redis_client, session_id, start=0, limit=5)
                await read_and_save(session_id)
                #TODO:ans에 답 추가

        if prompt_res[2] == 'X' or flag:
            cur.execute(sql[1])
            rows = cur.fetchall()
            if not rows:
                temp="검색된 결과가 없습니다."
                ans+=temp
                print(temp)
            else:
                temp=f'총 검색된 결과가 {len(rows)}개 있습니다. ' + (f'{len(rows)}' if len(rows) <= 5 else '상위 5') + '개의 검색 결과를 출력합니다.'
                ans+=temp
                print(temp)
                await generate_text(llm, question, rows, redis_client, session_id, start=0, limit=5)
                await read_and_save(session_id)
                #TODO:ans에 답 추가

    else:
        template = ChatPromptTemplate.from_messages(
            [
                ("system",
                 "You're a trustworthy AI assistant. Answer the question below. If your don't know, just say you don't know it."),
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
        response = chain_with_history.stream({"question": question},
                                             {"configurable": {"session_id": session_id}})
        for r in response:
            print(r.content,end="")
        #일단 stream 형식으로 출력만.
        #비동기 방식으로 전달하는 방법 추가 필요

# asyncio.run(langchain("예산 축제","test_session"))
# asyncio.run(read_and_save(session_id))