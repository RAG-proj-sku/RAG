# RAG

>Running FastAPI with uvicorn.<br>
FastAPI call Langchain with async and Langchain send chunk with streaming method.


수정사항
-
24.06.11<br>
RAG를 root폴더 사용.<br>
FastAPI와 Langchain을 모듈로 사용.<br>
하위 모듈을 참조할때 모듈을 못 읽는 오류-->sys.path추가<br>
하위 폴더의 가상환경을 root폴더의 환경으로 통일<br>
root에 requirements.txt를 만들고 하위 폴더의 요구사항을 가리킴.<br>
root 실행환경에서 환경변수를 가져오기 때문에 하위 모듈에서 제거.