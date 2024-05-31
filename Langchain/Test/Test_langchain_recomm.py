from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI

from Prompt.prompt_data import extract_list_from_question, recommend_event_prompt
from pgvec.conn import conn
from llm_openai.get_coord import get_coord
from llm_openai.embedding_text import get_openai_embedding
from dotenv import load_dotenv
import os
load_dotenv()

llm = ChatOpenAI(model=os.environ.get("Model_name"))
# 프롬프트로 리스트를 받은 다음 그걸로 sql진행

#####
# question = input("Question: ")
question = "인천에서 가까운 축제"
prompt = PromptTemplate(template=extract_list_from_question(), input_variables=["question"]).format(question=question)
prompt_res = [item.strip() for item in llm.invoke(prompt).content[1:-1].split(",")]
#####
# [location, nearby, subject, start_date, end_date] date.format(YYYY-MM-DD)
#####

#####
# Select "축제명", "개최장소", "축제시작일자", "축제종료일자", "전화번호", "홈페이지주소", "소재지도로명주소"
# FROM festival_embeddings
# WHERE {where_str}
# ORDER BY {order_str}
# LIMIT limit은 일단 30으로.
# select와 from은 고정
# where, order by, limit은 문자열 변수를 만들어 3개의 조건문을 진행하면서 만든다.
#####
print(prompt_res)
where_str = ""
order_str = ""
threshold = 0.4
if prompt_res[0] != 'X':
    if prompt_res[1]=='X':
        where_str = f'"소재지도로명주소" LIKE \'%{prompt_res[0]}%\''
    else:
        #좌표얻고 ORDER BY cord<->cord
        cord = get_coord(prompt_res[0])
        order_str = f'("좌표_vector"<->\'[{cord[0]},{cord[1]}]\')'

if prompt_res[2] != 'X':
    #축제명과 축제내영의 임베딩 평균
    #ORDER BY에 combo를 하고 threshold이상으로 구함
    embedded_subject = get_openai_embedding(prompt_res[2])
    name = f'1-(축제명_vector<=>\'{embedded_subject}\')'
    content = f'1-(축제내용_vector<=>\'{embedded_subject}\')'
    combo = f'({name}+{content})/2'

    if where_str!="":
        where_str += " AND "
    where_str +=f'{combo}>={threshold}'

    if order_str!="":
        order_str+=","
    order_str+=f'{combo} DESC'

if prompt_res[3] != 'X':
    #Where에 "축제시작일자">=start_date and "축제종료일자"<=end_date
    #만약 앞에서 ORDER_BY에 적혀있으면 쉼표로 다음정렬
    if where_str!="":
        where_str+=" AND "
    where_str+=f'"축제시작일자">=\'{prompt_res[3]}\' AND "축제종료일자"<=\'{prompt_res[4]}\''

sql='Select "축제명", "축제내용", "개최장소", "축제시작일자", "축제종료일자", "전화번호", "홈페이지주소", "소재지도로명주소" '
sql+='FROM festival_embeddings '
if where_str!="":
    sql+=f'WHERE {where_str} '
if order_str!="":
    sql+=f'ORDER BY {order_str} '
sql+='LIMIT 30'

cur = conn().cursor()
cur.execute(sql)
rows = cur.fetchall()


for num,r in enumerate(rows,start=1):
    event_details = {
        "event_name": r[0],
        "description": r[1],
        "location": r[2],
        "start_date": r[3],
        "end_date": r[4],
        "contact": r[5],
        "website": r[6],
        "address": r[7],
        "num":num
    }
    prompt = PromptTemplate(template=recommend_event_prompt(),
            input_variables=["event_name", "description", "location", "start_date", "end_date", "contact", "website", "address","num"])
    formatted_prompt = prompt.format(**event_details)

    print(llm.invoke(formatted_prompt).content)
    if num==5:
        break