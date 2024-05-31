from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI

from Prompt.prompt_data import *
from llm_openai.generate_recomm_text import generate_text
from pgvec.conn import conn
from llm_openai.create_sql_new import create_sql

from dotenv import load_dotenv
import os
load_dotenv()

llm = ChatOpenAI(model=os.environ.get("Model_name"))
#####
# question = input("Question: ")
question = "여수에서 가까운 축제"
check_recom = PromptTemplate(template=check_recommend_prompt(), input_variables=["question"]).format(question=question)
check = llm.invoke(check_recom).content
if check=='Yes':
    prompt = PromptTemplate(template=extract_list_from_question(), input_variables=["question"]).format(question=question)
    prompt_res = [item.strip() for item in llm.invoke(prompt).content[1:-1].split(",")]
    print(prompt_res)
    sql = create_sql(prompt_res)
    cur = conn().cursor()
    #####
    # sql = [First_sql, Second_sql]
    # Frist_sql => If have subject keyword, execute First_sql first.
    # When dont have any rows with excute First_sql, do Second_sql
    # 1차 쿼리의 결과가 없으면 없다고 출력하고, 2차 쿼리를 돌린다.
    #####

    flag = False
    if prompt_res[2]!='X':
        cur.execute(sql[0])
        rows = cur.fetchall()
        if len(rows)==0:
            print("키워드 검색 결과가 없습니다. 유사도 검색을 진행합니다.")
            flag = True
        else:
            print(f'키워드 검색 결과가 {len(rows)}개 있습니다. '
                  + (f'{len(rows)}' if len(rows) <= 5 else '상위 5') + '개의 검색 결과를 출력합니다.')
            generate_text(llm,rows)

    if prompt_res[2]=='X' or flag==True:
        cur.execute(sql[1])
        rows = cur.fetchall()
        if not rows:
            print("검색된 결과가 없습니다.")
        else:
            print(f'총 검색된 결과가 {len(rows)}개 있습니다. '
                  +(f'{len(rows)}' if len(rows)<=5 else '상위 5') + '개의 검색 결과를 출력합니다.')
        generate_text(llm,rows)

else:
    print(llm.invoke(question).content)