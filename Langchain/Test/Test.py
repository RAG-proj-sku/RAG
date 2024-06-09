from langchain_community.chat_message_histories import RedisChatMessageHistory
import os
from dotenv import load_dotenv
# print(RedisChatMessageHistory("test_session",url=os.environ.get("REDIS_URL")).messages)

"""
"event_name": event_details["event_name"],
"description": event_details["description"],
"location": event_details["location"],
"start_date": event_details["start_date"],
"end_date": event_details["end_date"],
"contact": event_details["contact"],
"website": event_details["website"],
"address": event_details["address"],
"num": event_details["num"]
"""

# ans=[]
# for i in range(5):
#     ans.append(i)
# res='\n'.join(str(i) for i in ans)
# print(res)
print("0. 종로한복축제\n한복을 중심으로 한 전통행사인 종로한복축제에 여러분을 초대합니다! 광화문광장에서 열리는 이번 행사는 전통과 현대가 만나는 아름다운 모습을 선보일 예정이에요. 2024년 10월 11일부터 12일까지 진행되며, 전화번호 02-2148-1807 또는 웹사이트를 통해 더 많은 정보를 확인할 수 있어요. 서울 종로구 새문안로3길 3, 6층에 위치한 이 행사에 많은 관심과 참여 부탁드립니다!\n1. 놀러와 대학로 차 없는 거리 축제\n대학로 대로변에서 차 없는 거리 행사가 열리는 '놀러와 대학로 차 없는 거리 축제'를 놓치지 마세요! 2024년 6월 17일에 시작하여 하루 동안 진행되는 이 행사는 다채로운 문화 프로그램과 흥겨운 이벤트로 가득할 것입니다. 대학로의 아름다운 풍경을 즐기며 즐거운 시간을 보내고 싶다면 꼭 참석해보세요. 자세한 정보는 www.jongno.go.kr에서 확인하세요!\n2. 2024 대학로 소나무길 거리예술제\n차없는 대학로 소나무길에서의 거리예술제가 개최됩니다! 이 특별한 이벤트에서는 다채로운 예술 퍼포먼스와 문화 경험을 만끽할 수 있어요. 2024년 6월 3일에 시작되는 이 행사에 참석하고 싶으신가요? 자세한 정보는 www.jongno.go.kr에서 확인해보세요. 함께 즐거운 시간 보내요! 🎭🎨🎉\n3. 개천절 대제전\n국조 단군의 개국을 기념하는 전통제례 봉행과 부대행사가 열리는 '개천절 대제전' 행사에 여러분을 초대합니다. 서울 사직동 단군성전에서 2024년 11월 3일에 시작되는 이 특별한 행사는 우리 역사와 전통에 대한 경외와 찬미를 담은 자리입니다. 자세한 정보는 http://blog.naver.com/lgb301에서 확인하실 수 있습니다. 국조 단군의 흔적을 따라가는 이 특별한 시간을 놓치지 마세요! 문의: 02-2148-1807.\n4. 제45회 서울연극제\n한국 연극발전을 위해 우수 창작극을 선보이는 제45회 서울연극제가 대학로에서 2024년 5월 1일부터 6월 30일까지 열립니다. 이번 행사에서는 다채로운 연극 작품들을 만나보실 수 있으며, 연극 예술의 아름다움을 경험할 수 있는 특별한 기회입니다. 자세한 정보는 http://www.stf.or.kr/ 에서 확인하실 수 있습니다. 연극을 사랑하고 새로운 예술 경험을 원하시는 분들께 적극 추천드립니다. 문의는 02-765-7500으로 연락해주세요. 함께 특별한 연극 여행을 떠나보세요!")