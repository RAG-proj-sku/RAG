# Introduce

## RAG
FastAPI와 Langchain의 root 폴더로 두 모듈을 사용하기 위해서 만듬
두 모듈을 사용하기 위해서 sys.path에 두 폴더를 추가

## Airflow
선행 Airflow root_dir에 requirments.txt를 만들고 compose_yaml에 build를 추가, 하위 모듈에서 env를 사용하기 위해 yaml에 추가, pgvector 이미지와 redis_langchain 이미지를 추가<br>
(Images<br>
pgvector - dag를 통해 Transform되는 데이터를 저장,<br>redis_langchain - langchain을 통해 생성되는 chat_history 저장<br>
)

### dags
ETL_Pgvec<br>
tasks는 5개
1. read_json을 통해 temp/json_data에 저장한 json파일을 읽어서 xcom으로 올림.
2. download를 통해 파일을 다운로드. 다운로드 받는 파일의 주소는 1번 task에서 xcom에 올린 주소를 읽어서 다운
3. 필요없는 행을 삭제후 저장
4. 연결후 xcom에 conn_id를 올림(체크 용도)
5. 임베딩후 pgvector에 저장하는 task. 좌표가 없는 경우 프롬프트를 이용하여 gpt를 통해 위도와 경도를 가져온다. gpt로 받아오는 위도와 경도가 있기 때문에 eval로 rows_to_insert에 append를 함. 중복을 체크하고 중복이 아니면 count++. count가 일정 횟수가 되면(현재 파일은 10) excute를 한다. (gpt로 받아온 위도와 경도는 정수로 변환해도 자동으로 문자열로 변하는듯?-> insert_query에서 위도와 경도를 vector로 변경하는 것은 직접 함 ARRAY[%s::FLOAT, %s::FLOAT])

## FastAPI
1. ask - 웹에서 json 형식으로 request를 보낸 데이터를 langchain에 전달해 StramingResponse로 비동기 출력
2. clear - 세션을 삭제
3. get_list - 채팅 리스트를 가져옴(아이디에 해당하는 세션에 세션+시간으로 채팅 리스트르 만듬)
4. get_history - 리스트에서 하나를 선택하면 웹에서 보내는 세션을 불러옴

## Langchain
컴퓨터의 성능을 이용하여 빠른 처리를 하기 위해 비동기로 처리하려고 ainvoke같이 비동기 위주로 구성.<br>uvicorn으로는 worker가 효율이 좋지 않아서 single로 돌린다고 함. gunicorn을 이용하여 worker을 구성하면 효율을 높일 수 있을 듯.<br>

흐름은<br>
fastapi로 호출을 받으면<br>
1. read_and_save실행
2. 현재 질문이 주제(여기서는 축제)에 관한 것인지 체크(gpt vs ML)<br>
2-1. 현재 질문이 재귀형식으로 받은 질문일 경우 체크과정을 패스.(만약 재귀 과정을 2번 이상 진행하면 기본 대화로 전환) 
3. 질문이 주제에 관한 질문이면 질문을 리스트 형식으로 변환
4. 리스트 형식의 데이터를 이용하여 sql 쿼리문을 작성
5. 리스트 데이터에 따라서 조건문 진행

만약 질문이 주제에 관한 질문이 아닐경우 else로 진행.<br>
1. 현재 세션의 대화기록을 가져와서 history에 저장
2. gpt에게 현재 질문과 이전 질문들을 전달하고 현재 질문이 문맥과 관련있는지 파악
3. 문맥과 관련이 있을때 최근 질문부터 차례대로 비교하면서 해당하는 질문을 가져옴.
4. 현재 질문을 연관 질문과 병합하여 재귀형식으로 다시 실행.

현재 질문이 주제에 관한 질문도 아닐경우 일반 gpt로 답을 함.<br>
* limit history


기본적으로 모든 질문 1개당 1개의 답을 redis에 저장을 한다.<br>
Langchain/Test/Test_chat_history_3.py예시의 25번 라인에 있는 RunnableWithMessageHistory의 경우 1개의 질문당 1개의 답을 하는 형식으로 현재 repo의 출력방식과 진행하는 방향성이 다른 것을 확인. (반복문으로 답을 생성)<br>
또한 RunnableWithMessageHistory의 경우 RedisChatMessageHistory으로 해당 세션의 전체 대화기록을 전달함.<br>
해당 문제를 해결하기 위해 RedisChatMessageHistory을 overriding하여 사용.(history/limit_history.py)<br>
```yaml
@property
def messages(self) -> List[BaseMessage]:
    _items = self.redis_client.lrange(self.key, 0, 2*self.limit-1)
    items = [json.loads(m.decode("utf-8")) for m in _items[::-1]]
    messages = messages_from_dict(items)
    return messages
```
message 속성에서 특정 세션의 list를 lrange로 받아서 리턴하는 것을 확인 할 수 있음.<br>

* read_and_save and history_session

redis/save_message의 read_and_save의 경우 반복문의 xadd를 통해 redis에 스트리밍형식으로 저장한 문자열을 읽어서 redis에 저장하기 위한 모듈.<br>
history/history_session의 Message_history_with_logger의 경우 위의 read_and_save같은 방식으로 답을 저장하는 경우 현재 생성하는 답변의 id가 이전과 다르다고 출력하는 로그를 생략하기 위해서 사용.<br>

* add_message

async_and_generate에 있는 add_message는 async_normal_string과 generate_text에서 사용하는 모듈로 파라미터로 전달하는 message를 xadd(스트리밍 형식)으로 redis에 저장하는 모듈