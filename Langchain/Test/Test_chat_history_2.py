from langchain_openai import ChatOpenAI
from langchain.chains import ConversationChain
from langchain.memory import ConversationBufferMemory, ConversationBufferWindowMemory

import os
from dotenv import load_dotenv
load_dotenv()

llm = ChatOpenAI(model=os.environ.get("Model_name"), temperature=0.0)

memory = ConversationBufferMemory()
# memory = ConversationBufferWindowMemory(k=5)

conversation = ConversationChain(
    llm=llm,
    memory = memory
)
memory.save_context({"input": "내 이름은 ASA야."},
                    {"output": "안녕하세요 ASA님! 만나서 반가워요. 무엇을 도와드릴까요?"})
print(conversation.invoke("방금전에 말한 내 이름이 뭐야?"))

print(memory)