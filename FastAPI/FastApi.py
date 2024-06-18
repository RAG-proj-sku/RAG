from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from starlette.responses import StreamingResponse
import asyncio
from typing import AsyncGenerator

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent/"Langcahin"))
sys.path.append(str(Path(__file__).resolve().parent/"FastAPI"))
import Langchain.Langchain_recomm_festi as LC


app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 모든 출처 허용
    allow_credentials=True,
    allow_methods=["*"],  # 모든 HTTP 메서드 허용
    allow_headers=["*"],  # 모든 헤더 허용
)

@app.post("/ask")
async def ask_question(request: Request):
    data = await request.json()
    #채팅이 없으면 아이디에 append하기
    from Langchain.redis_.redis_client import client
    import os
    import json
    redis_client = client(os.environ.get("REDIS_URL"))
    data_sender = data["sender"]
    if redis_client.lrange(f"message_store:{data_sender}",0,1)==[]:
        message = {"createTime": data["sender"][-19:],"message": data["message"]}
        redis_client.lpush(f"message_store:{data_sender[0:-20]}",json.dumps(message))
    return StreamingResponse(LC.langchain(data["message"], data["sender"]), media_type='text/plain')

@app.delete("/clear")
async def clear_log(request: Request):
    data = await request.json()
    print(data)
    import Langchain.history.history_session as hs
    hs.clear_session(data["userIdTime"])

@app.post("/get_list")
async def get_list(request: Request):
    data = await request.json()
    from FastAPI.redis.load_chat_list import load_chat_list
    return load_chat_list(data['sender'])

@app.post("/get_history")
async def get_history(request: Request):
    data = await request.json()
    from FastAPI.redis.load_chat_history import load_chat_history
    return load_chat_history(data['sender'])



########

async def test_string_stream(data: str) -> AsyncGenerator[str, None]:
    for chunk in data:
        await asyncio.sleep(0.02)
        yield chunk

@app.get("/stream_string")
async def stream_string():
    data = "Please describe South Korea in 50 tokens or less, In Korean."
    return StreamingResponse(test_string_stream(data), media_type="text/plain")

# from fastapi.responses import HTMLResponse
# @app.get("/test_chat", response_class=HTMLResponse)
# async def get_chat_page():
#     import FastAPI.Test.Test_chat as tc
#     return tc.test_get_chat()

@app.post("/test_ask")
async def ask_question(request: Request):
    data = await request.json()
    import Langchain.Test.Test_history_recomm_streaming as test
    return StreamingResponse(test.langchain(data["message"], data["sender"]), media_type='text/plain')

from fastapi.responses import HTMLResponse
@app.get("/test_chat", response_class=HTMLResponse)
async def test_chat():
    import FastAPI.Test.Test_chat as tc
    return tc.test_get_chat()
    

from fastapi.responses import HTMLResponse
@app.get("/test_get_history", response_class=HTMLResponse)
async def test_get_history(request: Request):
    import FastAPI.Test.Test_get_history as gh
    return gh.test_get_history()

@app.get("/test_get_list", response_class=HTMLResponse)
async def test_get_list(request: Request):
    import FastAPI.Test.Test_get_list as gl
    return gl.test_get_list()

# uvicorn FastApi:app --reload --port 9090