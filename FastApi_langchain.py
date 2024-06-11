import uvicorn

import sys
import os
from dotenv import load_dotenv
load_dotenv()

project_root = os.path.join(os.getcwd(), 'Langchain')
sys.path.append(project_root)


if __name__ == "__main__":
    uvicorn.run("FastAPI.FastApi:app", host="0.0.0.0", port=9000, reload=True)
