from fastapi import FastAPI
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
import os
load_dotenv()

app = FastAPI()
@app.get("/test")#8080
def test():
    llm = ChatOpenAI(model=os.environ.get("Model_name"))
    response = llm.invoke("2+3이 뭐야?")
    return response.content
    
# uvicorn FastAPI:app --reload --port 8080
