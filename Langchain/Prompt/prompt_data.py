from datetime import datetime

from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from langchain_core.prompts import ChatPromptTemplate


def get_cord_prompt():
    return"""
Please provide the latitude and longitude for a given location.
Format only latitude, longitude. Not any message.

location = {location}
"""

def trans_question():
    return """
Expand the context based on the included number and count in the sentence. By default, the starting number is 0 and the count is 5.

- 예시1: '김치와 관련된 축제 7개' -> '김치와 관련된 축제 0번부터 7개'
- 예시2: '서울에서 가까운 축제 6번부터' -> '서울에서 가까운 축제 6번부터 5개'
- 예시3: '인천에서 열리는 축제' -> '인천에서 열리는 축제 0번부터 5개'

If brackets are included at the end, leave the brackets as they are and output.

- 예시4: '김치와 관련된 축제 7개[2개더]' -> '김치와 관련된 축제 0번부터 7개[2개더]'
- 예시5: '서울에서 가까운 축제 6번부터[3개더]' -> '서울에서 가까운 축제 6번부터 5개[3개더]'
- 예시6: '인천에서 열리는 축제[4개 더]' -> '인천에서 열리는 축제 0번부터 5개[4개 더]'

Output only the result.
Question:{question}
"""

def tran_question_addition():
    return """
If brackets [] are included, additionally adjust the starting number and count accordingly.

- 예시1: '김치와 관련된 축제 0번부터 7개[5개 더]' -> '김치와 관련된 축제 7번부터 5개'
- 예시2: '서울에서 가까운 축제 6번부터 5개[2개 더]' -> '서울에서 가까운 축제 11번부터 2개'
- 예시3: '김밥 축제 6번부터 5개[29번부터 3개]' -> '김밥 축제 29번부터 3개'

Only output the result.
Question:{question}
"""

def extract_list_from_question():
    return f'Today = {datetime.today().strftime("%Y-%m-%d")}'+"""
Below are examples for extracting the required information from questions. If the period mentioned only includes a month, assume the current year with the start date as YYYY-MM-01 and the end date as YYYY-MM-last day.
Do not post any message. Only print [location, nearby, subject, start_date, end_date, start, count] in Korean.
For 'start', indicate the starting position.
For 'count', indicate the number of items to be listed.
[start] and [count] have default values of '0', '5'.
If there is nothing to write at that location, write ‘X’.

Note: Do not include '축제' in the 'subject' field. 

Example 1: 서울에서 가까운 축제중에 커피와 관련된 축제 3번부터 10번까지
Answer: [서울, 가까운, 커피, X, X, 3, 10]

Example 2: 서울에서 열리는 축제중 7월에 열리는 축제 10개만 알려줘
Answer: [서울, X, X, 2024-07-01, 2024-07-31, 0, 10]

Example 3: 6월에서 7월사이에 열리는 축제 중에 민속촌과 관련있는 축제 6번부터 말해줘
Answer: [X, X, 민속촌, 2024-06-01, 2024-07-31, 6, 5]

Example 4: 사탕과 관련되 있는 축제 7개
Answer: [X, X, 사탕, X, X, 0, 7]

Example 5: 서울 축제
Answer: [서울, X, X, X, X, 0, 5]

Example 6: 강원도에서 열리는 축제
Answer: [강원, X, X, X, X, 0, 5]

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
Num : {num}

Based on the given information, craft an engaging recommendation that will spark interest in the potential attendee.
The output should be in Korean and should be no more than 300 tokens.
And output should be below format. Must write num first.

## {num}. **{event_name}**

- **장소:** {location}
- **기간:** {start_date} - {end_date}  
- **연락처:** {contact}  
- **웹사이트:** {website}
- **주소:** {address}  

### 이벤트 소개
- {description}
- {event_name}는 여러분에게 다양한 경험을 선사할 것입니다. {location}에서 열리는 이 이벤트는 {start_date}에 시작하여 {end_date}에 종료됩니다. {description}을 통해 {location}에서 좋은 시간을 보내실 수 있습니다. {contact}로 문의하거나 웹사이트를 확인해 자세한 정보를 얻을 수 있습니다. 이 특별한 이벤트를 놓치지 마세요!
반드시 num로 준 숫자를 그대로 사용하세요. 웹사이트가 비어있으면 웹사이트 항목을 출력하지 마세요.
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

Question: {question}
"""