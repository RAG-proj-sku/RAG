from langchain_core.prompts import ChatPromptTemplate
from langchain_core.runnables.history import RunnableWithMessageHistory

from Prompt.prompt_data import recommend_event_prompt_Chatprompt
from history.limit_history import limit_history


def generate_text(llm, question, rows, redis_value, start=0, limit=5):
    ans = ""
    for num, r in enumerate(rows[start:limit], start=start):
        event_details = {
            "event_name": r[0],
            "description": r[1],
            "location": r[2],
            "start_date": r[3],
            "end_date": r[4],
            "contact": r[5],
            "website": r[6],
            "address": r[7]
        }
        template = ChatPromptTemplate.from_messages([recommend_event_prompt_Chatprompt(event_details)])

        # TODO:Runnable에 input을 여러개 하면 안됨. 프롬프트에 먼저 삽입을하고 호출하는 방향으로 ㄱㄱ.
        #Runnableparallel을 이용? 병렬처리를 해서 데이터를 input?
        chain_with_history = RunnableWithMessageHistory(
            template|llm,
            lambda session_id: limit_history(session_id, url=redis_value[1], limit=20),
            input_messages_key="num"
        )
        num = str(num)
        #ans.append llm.invoke
        print(chain_with_history.invoke(
            {"num":num},
            {"configurable": {"session_id": redis_value[0]}}).content
        )
        #ans에 문제열을 append
    #TODO:현재 1문 1답이 아닌 limit번으로 나뉨. input으로 질문을 넣고 답으로 전체를 묶어서 일관성을 유지.
    #ans를 선언하고 loop를 돌면서 받은 답을 loop가 끝나면 저장
    #그러면 ans가 loop를 돌기전에 종료를 하면 저장이 안되니 try-except로 저장을 하는 방법도 생각.
    #문제는 강제로 종료하면 저장할 시간이 없이 끝나는데, 임시 파일을 만들고 loop가 돌때 마다 저장을하고 DB에 저장이 되면 삭제
    #프로그램이나 코드를 실행하면 파일이 있는지 체크를 하고 있으면 DB에 저장하고 삭제하는 방법?
    #Redis에 비동기 방식으로 출력과 동시에 저장이 되는 방식..?

