from langchain_community.utilities import SQLDatabase
from langchain_openai import ChatOpenAI
from langchain.chains import create_sql_query_chain
from langchain.vectorstores.PGVector import PGVector

from pgvec.conn import conn_uri
from dotenv import load_dotenv
import os
load_dotenv()

db = SQLDatabase.from_uri(conn_uri())

llm = ChatOpenAI(model=os.environ.get("Model_name"))
chain = create_sql_query_chain(llm, db)

response = chain.invoke({"question": "서울과 가까운 축제는 뭐가 있어?","return_vector_store": True})
#축제명, 축제내용, 개최장소, 좌표는 vector쿼리를 사용하게 해야됨.
print(response)