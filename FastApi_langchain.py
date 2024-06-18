import uvicorn

import sys
import os
from dotenv import load_dotenv
load_dotenv()

for i in ["Langchain", "FastAPI"]:
    sys.path.append(os.path.join(os.getcwd(),i))

#Test
sys.path.append(os.path.join(os.getcwd(),"Langchain/Test"))

if __name__ == "__main__":
    uvicorn.run("FastAPI.FastApi:app", host="0.0.0.0", port=9000, reload=True)
