from langchain_core.prompts import PromptTemplate

from Prompt.prompt_data import recommend_event_prompt


def generate_text(llm, rows):
    for num, r in enumerate(rows, start=1):
        event_details = {
            "event_name": r[0],
            "description": r[1],
            "location": r[2],
            "start_date": r[3],
            "end_date": r[4],
            "contact": r[5],
            "website": r[6],
            "address": r[7],
            "num": num
        }
        prompt = PromptTemplate(template=recommend_event_prompt(),
                                input_variables=["event_name", "description", "location", "start_date", "end_date",
                                                 "contact", "website", "address", "num"])
        formatted_prompt = prompt.format(**event_details)

        print(llm.invoke(formatted_prompt).content)
        if num == 5:
            break
