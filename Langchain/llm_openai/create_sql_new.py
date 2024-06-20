from llm_openai.get_coord import get_coord
from llm_openai.embedding_text import get_openai_embedding

#####
# 기존 벡터 쿼리의 평균을 이용한 필터링은 문제가 발생할 여지가 있다고 판단.
# 또한 벡터 쿼리의 결과가 같을 확률이 매우 희박하다고 생각하여, 순차 정렬이 아닌 가중치를 이용해서 정렬로 바꿈.
# 기존은 주제에 대한 평균 -> 위치 이렇게 되있었는데, 이를 '평균+위치 가중치'로 바꿔서 정렬이 안되는 문제를 해결하려고 함.
# 단 아래의 쿼리문은 키워드가 있을때를 가정하고 만들어서 기존 create_sql을 수정해야 함.
#####
# First_sql
# (
#     SELECT "축제명", "축제내용", "개최장소", "축제시작일자", "축제종료일자", "전화번호", "홈페이지주소", "소재지도로명주소"
#     FROM festival_embeddings
#     WHERE "축제명" LIKE '%{키워드}%' OR "축제내용" LIKE '%{키워드}%'
# )
# Second_sql
# (
#     SELECT "축제명", "축제내용", "개최장소", "축제시작일자", "축제종료일자", "전화번호", "홈페이지주소", "소재지도로명주소"
#     FROM (
#         SELECT "축제명", "축제내용", "개최장소", "축제시작일자", "축제종료일자", "전화번호", "홈페이지주소", "소재지도로명주소"
#         FROM festival_embeddings
#         WHERE "축제명" NOT LIKE '%{키워드}%' AND "축제내용" NOT LIKE '%{키워드}%'
# 				AND (("축제명_vector" <=> 주제_임베딩값) * 0.5 + ("축제내용_vector" <=> 주제_임베딩값) * 0.5) >= threshold
#         ORDER BY (("축제명_vector" <=> 주제_임베딩값) * 0.5 + ("축제내용_vector" <=> 주제_임베딩값) * 0.5 + ("좌표_vector" <=> 좌표_임베딩값) * 0.3) DESC
#         LIMIT 30
#     ) AS sorted_festivals
# )
# LIMIT 30;
#####

def create_sql(prompt_res):
    try:
        where_str = ""
        order_str = ""
        First_sql = ""
        threshold = 0.4
        if prompt_res[0] != 'X':
            if prompt_res[1] == 'X':
                where_str = f'"소재지도로명주소" LIKE \'%{prompt_res[0]}%\''
            else:
                # 좌표얻고 ORDER BY cord<->cord
                cord = get_coord(prompt_res[0])
                order_str = f'("좌표_vector"<->\'[{cord[0]},{cord[1]}]\')*0.3'

        if prompt_res[3] != 'X':
            # Where에 "축제시작일자">=start_date and "축제종료일자"<=end_date
            # 만약 앞에서 ORDER_BY에 적혀있으면 쉼표로 다음정렬
            if where_str != "":
                where_str += " AND "
            where_str += f'"축제시작일자">=\'{prompt_res[3]}\' AND "축제종료일자"<=\'{prompt_res[4]}\''

        if prompt_res[2] != 'X':
            embedded_subject = get_openai_embedding(prompt_res[2])
            name = f'1-(축제명_vector<=>\'{embedded_subject}\')'
            content = f'1-(축제내용_vector<=>\'{embedded_subject}\')'
            combo = f'({name}+{content})/2'

            First_sql = 'SELECT "축제명", "축제내용", "개최장소", "축제시작일자", "축제종료일자", "전화번호", "홈페이지주소", "소재지도로명주소" '
            First_sql += 'FROM festival_embeddings '
            First_sql += f'WHERE "축제명" LIKE \'%{prompt_res[2]}%\' OR "축제내용" LIKE \'%{prompt_res[2]}%\''+(f' AND {where_str} ' if where_str!="" else "")
            if order_str != "":
                First_sql += f'ORDER BY {order_str} '
            First_sql += 'LIMIT 30'

            if where_str != "":
                where_str += " AND "
            where_str += f'{combo}>={threshold}'

            if order_str != "":
                order_str += " + "
            order_str += f'{combo} DESC'

        sql = 'Select "축제명", "축제내용", "개최장소", "축제시작일자", "축제종료일자", "전화번호", "홈페이지주소", "소재지도로명주소" '
        sql += 'FROM festival_embeddings '
        if where_str != "":
            sql += f'WHERE {where_str} '
        if order_str != "":
            sql += f'ORDER BY {order_str} '
        sql += 'LIMIT 30'

        return [First_sql, sql]
    except:
        return False