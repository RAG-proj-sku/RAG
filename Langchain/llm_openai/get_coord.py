from langchain_core.prompts import PromptTemplate
from langchain_openai import ChatOpenAI

from Prompt.prompt_data  import get_cord_prompt
import os
from dotenv import load_dotenv
load_dotenv()

#####
# list = [item.strip() for item in llm.invoke(prompt).content[1:-1].split(",")]
# >> [location, nearby, subject, start_date, end_date] date.format(YYYY-MM-DD)
#####

def get_coord(location):
    llm = ChatOpenAI(model=os.environ.get("Model_name"))
    template = get_cord_prompt()
    formatted_prompt = PromptTemplate(template=template, input_variables=["location"]).format(location=location)
    return [i.strip() for i in llm.invoke(formatted_prompt).content.split(",")]