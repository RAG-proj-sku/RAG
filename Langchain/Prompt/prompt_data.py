from datetime import datetime

from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate


def get_cord_prompt():
    return"""
Please provide the latitude and longitude for a given location.
Format only latitude, longitude. Not any message.

location = {location}
"""
def extract_list_from_question():
    return f'Today = {datetime.today().strftime("%Y-%m-%d")}'+"""
Based on the examples, extract the required information from the following questions. If the period mentioned only includes a month, assume the current year with the start date as YYYY-MM-01 and the end date as YYYY-MM-last day.
Do not post any message. Only print [location, nearby, subject, start_date, end_date] in Korean.
If there is nothing to write at that location, write ‘X’.

Ex1: 서울에서 가까운 축제중에 커피와 관련된 축제는?
ans: [서울, 가까운, 커피, X, X]

Ex2: 서울에서 열리는 축제중 7월에 열리는 축제는?
ans: [서울, X, X, 2024-07-01, 2024-07-31]

Ex3: 6월에서 7월사이에 열리는 축제 중에 민속촌과 관련있는 축제는?
ans: [X, X, 민속촌, 2024-06-01, 2024-07-31]

Ex4: 사탕과 관련되 있는 축제
ans: [X, X, 사탕, X, X]

Ex5: 사탕에 관한 축제, 인천에서
ans: [인천, X, 사탕, X, X]
###
Q: {question}
"""

def recommend_event_prompt():
    return"""
You are now an assistant who will provide a detailed and engaging recommendation for the given event information.
Here are the details of the event:
Event Name: {event_name}
Description: {description}
Location: {location}
Start Date: {start_date}
End Date: {end_date}
Contact: {contact}
Website: {website}
Address: {address}

Based on the given information, craft an engaging recommendation that will spark interest in the potential attendee.
The output should be in Korean and should be no more than 300 tokens.
And output should be below format. Must write num first.

{num}. Event name
recommendation for event information
"""

def recommend_event_prompt_Chatprompt(e):
    prompt = ChatPromptTemplate.from_messages([
        SystemMessage(
            content="You are an assistant who will provide a detailed and engaging recommendation for the given event information."
                    "Based on the given information, I will craft an engaging recommendation that will spark interest in the potential attendee."
                    "The output will be in Korean and no more than 300 tokens."
                    "If num is given, enter {num} appropriately."
                    "Here is the format for the recommendation:\n"
                    "num. Event name\n"
                    "recommendation for event information"),
        HumanMessage(content=f"""
    Here are the details of the event:
    Event Name: {e['event_name']}
    Description: {e['description']}
    Location: {e['location']}
    Start Date: {e['start_date']}
    End Date: {e['end_date']}
    Contact: {e['contact']}
    Website: {e['website']}
    Address: {e['address']}
    """),
        AIMessage(
            content="{num}. Event name\n"
                    "recommendation for event information"),
    ])
    return prompt

def check_recommend_prompt():
    return"""
Determine if the user's question is related to a festival, event, or celebration.
Even if the question includes specific timing or conditions, confirm if it is related to a festival, event, or celebration.
If the question is related to a festival, event, or celebration, answer 'Yes'. If it is not, answer 'No'.
Answer 'Yes' or 'No' only.
###
Question: {question}
"""