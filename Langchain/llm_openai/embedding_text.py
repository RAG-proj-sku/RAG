from langchain_openai import OpenAIEmbeddings
from dotenv import load_dotenv
load_dotenv()

def get_openai_embedding(text):
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small",dimensions="512")
    response = embeddings.embed_query(text)
    return response