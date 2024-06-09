from langchain_openai import ChatOpenAI

import os
from dotenv import load_dotenv
load_dotenv()

llm = ChatOpenAI(model=os.environ.get("Model_name"), temperature=0.0)

for chunk in llm.stream("대한민국을 설명해줘 100토큰 이내로."):
    print(chunk.content, flush=True,end="")