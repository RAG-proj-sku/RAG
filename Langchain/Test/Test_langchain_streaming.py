import asyncio
from typing import AsyncGenerator

from langchain_openai import ChatOpenAI

import os
from dotenv import load_dotenv
load_dotenv()

async def medi():
    async for con in Test_streaming():
        yield con


async def Test_streaming() -> AsyncGenerator[str, None]:
    llm = ChatOpenAI(model=os.environ.get("Model_name"), temperature=0.0)

    async for chunk in llm.astream("대한민국을 설명해줘 100토큰 이내로."):
        await asyncio.sleep(0.01)
        print(chunk.content, flush=True, end="")
        yield chunk.content

# asyncio.run(Test_streaming())
