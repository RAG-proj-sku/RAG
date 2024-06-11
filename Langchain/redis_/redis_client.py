from langchain_community.utilities.redis import get_client
def client(redis_url:str):
    return get_client(redis_url=redis_url)