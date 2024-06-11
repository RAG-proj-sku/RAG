from fastapi import FastAPI, Query, Request
from fastapi.middleware.cors import CORSMiddleware

from starlette.responses import StreamingResponse
import asyncio
from typing import AsyncGenerator

from langchain_openai import ChatOpenAI
import os
from dotenv import load_dotenv

import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent/"Langcahin"))
import Langchain.Langchain_recomm_festi as LC

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 모든 출처 허용
    allow_credentials=True,
    allow_methods=["*"],  # 모든 HTTP 메서드 허용
    allow_headers=["*"],  # 모든 헤더 허용
)
# @app.get("/ask")
# async def ask(question: str = Query(...), session_id: str = Query(...)):
#     return StreamingResponse(LC.langchain(question, session_id), media_type="text/plain")

# from Langchain.Test.Test_langchain_streaming import medi
# @app.get("/ask")
# async def ask():
#     return StreamingResponse(medi(), media_type="text/plain")

@app.post("/ask")
async def ask_question(request: Request):
    data = await request.json()
    return StreamingResponse(LC.langchain(data["message"], data["sender"]), media_type='text/plain')

@app.post("/clear")
async def clear_log(request: Request):
    data = await request.json()
    import Langchain.history.history_session as hs
    hs.clear_session(data["sender"])
    

async def test_send_stream(data: str) -> AsyncGenerator[str, None]:
    async for chunk in llm.astream(data):  # Using the async stream
        if hasattr(chunk, 'content'):
            text_chunk = chunk.content
            print(text_chunk,end="", flush=True)
        else:
            text_chunk = str(chunk)
        await asyncio.sleep(0.01)  # 0.1초 대기 후 다음 문자 출력
        yield text_chunk
    print("")

async def char_stream(data: str) -> AsyncGenerator[str, None]:
    async for chunk in test_send_stream(data):
        yield chunk

async def test_string_stream(data: str) -> AsyncGenerator[str, None]:
    for chunk in data:
        await asyncio.sleep(0.02)
        yield chunk

@app.get("/stream")
async def stream_data():
    data = "Please describe South Korea in 50 tokens or less, In Korean."
    return StreamingResponse(test_string_stream(data), media_type="text/plain")

# @app.get("/test_stream", response_class=HTMLResponse)
# async def get(question: str = Query(...), session_id: str = Query(...)):
#     html_content = f"""
#     <!DOCTYPE html>
#     <html>
#         <head>
#             <title>Stream Example</title>
#         </head>
#         <body>
#             <h1>Streaming Data</h1>
#             <div id="stream"></div>
#             <script>
#                 async function fetchStream() {{
#                     const question = "{question}";
#                     const session_id = "{session_id}";
#                     const url = `/ask?question=${{encodeURIComponent(question)}}&session_id=${{session_id}}`;
#                     const response = await fetch(url);
#                     const reader = response.body.getReader();
#                     const decoder = new TextDecoder();
#                     const streamElement = document.getElementById('stream');

#                     while (true) {{
#                         const {{ done, value }} = await reader.read();
#                         if (done) {{
#                             break;
#                         }}
#                         const text = decoder.decode(value, {{ stream: true }});
#                         streamElement.innerHTML += text.replace(/\\n/g, "<br>");
#                     }}
#                 }}

#                 fetchStream();
#             </script>
#         </body>
#     </html>
#     """
#     return HTMLResponse(content=html_content)
    
# uvicorn FastApi:app --reload --port 9090
