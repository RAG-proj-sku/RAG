import asyncio

from langchain_core.prompts import PromptTemplate, MessagesPlaceholder, ChatPromptTemplate
from langchain_core.runnables.history import RunnableWithMessageHistory
from langchain_openai import ChatOpenAI

from async_and_generate.async_string import async_normal_string
from history.history_session import Message_history_with_logger
from redis_.redis_client import client
from redis_.save_message import read_and_save
from Prompt.prompt_data import check_recommend_prompt, extract_list_from_question
from history.limit_history import limit_history
from async_and_generate.generate_recomm_text import generate_text
from pgvec.conn import conn
from llm_openai.create_sql_new import create_sql

import os
# from dotenv import load_dotenv
# load_dotenv()
REDIS_URL = os.environ.get('REDIS_URL')


async def langchain(question, session_id):
    redis_client = client(REDIS_URL)
    llm = ChatOpenAI(model=os.environ.get("Model_name"))
    await read_and_save(session_id, redis_client)
    check_recom = PromptTemplate(template=check_recommend_prompt(),
                                 input_variables=["question"]).format(question=question)
    check = llm.invoke(check_recom).content
    if check == 'Yes':
        prompt = PromptTemplate(template=extract_list_from_question(),
                                input_variables=["question"]).format(question=question)
        prompt_res = [item.strip() for item in llm.invoke(prompt).content[1:-1].split(",")]
        print(prompt_res)
        sql = create_sql(prompt_res)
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
            if len(rows) == 0:
                async for con in async_normal_string("키워드 검색 결과가 없습니다. 유사도 검색을 진행합니다.", session_id, redis_client):
                    yield con
                flag = True
            else:
                async for con in async_normal_string(f'키워드 검색 결과가 {len(rows)}개 있습니다. ' + (
                        f'{len(rows)}' if len(rows) <= 5 else '상위 5') + '개의 검색 결과를 출력합니다.', session_id, redis_client):
                    yield con
                async for con in generate_text(llm, question, rows, redis_client, session_id, start=0, limit=5):
                    yield con
                await read_and_save(session_id, redis_client)

        if prompt_res[2] == 'X' or flag:
            cur.execute(sql[1])
            rows = cur.fetchall()
            if not rows:
                async for con in async_normal_string("검색된 결과가 없습니다.", session_id, redis_client):
                    yield con
            else:
                async for con in async_normal_string(f'총 검색된 결과가 {len(rows)}개 있습니다. ' +
                                                     (f'{len(rows)}' if len(rows) <= 5 else '상위 5개의 검색 결과를 출력합니다.'),
                                                     session_id, redis_client):
                    yield con
                async for con in generate_text(llm, question, rows, redis_client, session_id, start=0, limit=5):
                    yield con
                await read_and_save(session_id, redis_client)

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
        chain_with_history = Message_history_with_logger(chain,REDIS_URL)
        async for r in chain_with_history.astream({"question": question}, {"configurable": {"session_id": session_id}}):
            print(r.content,end="",flush=True)
            yield r.content


async def test_normal_string():
    async for chunk in async_normal_string("test", "test"):
        pass


if __name__ == "__main__":
    asyncio.run(test_normal_string())
