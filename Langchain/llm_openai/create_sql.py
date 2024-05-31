from llm_openai.get_coord import get_coord
from llm_openai.embedding_text import get_openai_embedding

#####
# Select "축제명", "개최장소", "축제시작일자", "축제종료일자", "전화번호", "홈페이지주소", "소재지도로명주소"
# FROM festival_embeddings
# WHERE {where_str}
# ORDER BY {order_str}
# LIMIT limit은 일단 30으로.
# select와 from은 고정
# where, order by, limit은 문자열 변수를 만들어 3개의 조건문을 진행하면서 만든다.
#####

def create_sql(prompt_res, question):
    where_str = ""
    order_str = ""
    threshold = 0.4
    if prompt_res[0] != 'X':
        if prompt_res[1] == 'X':
            where_str = f'"소재지도로명주소" LIKE \'%{prompt_res[0]}%\''
        else:
            # 좌표얻고 ORDER BY cord<->cord
            cord = get_coord(prompt_res[0])
            order_str = f'("좌표_vector"<->\'[{cord[0]},{cord[1]}]\')'

    if prompt_res[2] != 'X':
        # 축제명과 축제내용의 임베딩 평균
        # ORDER BY에 combo를 하고 threshold이상으로 구함
        # embedded_subject = get_openai_embedding(prompt_res[2])
        # name = f'1-(축제명_vector<=>\'{embedded_subject}\')'
        # content = f'1-(축제내용_vector<=>\'{embedded_subject}\')'
        # combo = f'({name}+{content})/2'
        #
        # if where_str != "":
        #     where_str += " AND "
        # where_str += f'{combo}>={threshold}'
        #
        # if order_str != "":
        #     order_str += ","
        # order_str += f'{combo} DESC'

        if where_str != "":
            where_str += " AND "
        where_str += f'"축제명" LIKE \'%{prompt_res[2]}%\' OR "축제내용" LIKE \'%{prompt_res[2]}%\''

    if prompt_res[3] != 'X':
        # Where에 "축제시작일자">=start_date and "축제종료일자"<=end_date
        # 만약 앞에서 ORDER_BY에 적혀있으면 쉼표로 다음정렬
        if where_str != "":
            where_str += " AND "
        where_str += f'"축제시작일자">=\'{prompt_res[3]}\' AND "축제종료일자"<=\'{prompt_res[4]}\''

    if all(i == 'X' for i in prompt_res):
        where_str=f'"축제명" LIKE \'%{question}%\''

    sql = 'Select "축제명", "축제내용", "개최장소", "축제시작일자", "축제종료일자", "전화번호", "홈페이지주소", "소재지도로명주소" '
    sql += 'FROM festival_embeddings '
    if where_str != "":
        sql += f'WHERE {where_str} '
    if order_str != "":
        sql += f'ORDER BY {order_str} '
    sql += 'LIMIT 30'
    return sql