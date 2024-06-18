import uvicorn
import sys
import os
from dotenv import load_dotenv
from pyngrok import ngrok

load_dotenv()

for i in ["Langchain", "FastAPI"]:
    sys.path.append(os.path.join(os.getcwd(), i))

# Test
sys.path.append(os.path.join(os.getcwd(), "Langchain/Test"))

if __name__ == "__main__":
    app = "FastAPI.FastApi:app"

    # ngrok을 사용하여 공개 URL 생성
    ngrok_auth_token = os.environ.get("NGROK_AUTH_TOKEN")
    ngrok.set_auth_token(ngrok_auth_token)
    public_url = ngrok.connect(addr="9000")
    print("Public URL:", public_url.public_url)

    try:
        # FastAPI 서버 실행
        uvicorn.run(app, host="localhost", port=9000, reload=True)
    finally:
        # ngrok 연결 종료
        ngrok.disconnect(public_url.public_url)
        ngrok.kill()
