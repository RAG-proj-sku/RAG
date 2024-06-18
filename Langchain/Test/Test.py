import re


def adjust_numbers_in_question(question):
    numbers = list(map(int, re.findall(r'\d+', question)))
    if len(numbers) == 3:
        first_number = numbers[0] + numbers[1]
        second_number = numbers[-1]
    else:
        first_number = numbers[2]
        second_number = numbers[3]
    new_question = re.sub(r'(\d+번부터 \d+개)', f'{first_number}번부터 {second_number}개', question)
    return new_question[:new_question.find('[')]


# 예제 사용
question = "김치와 관련된 축제 0번부터 7개[2번부터 5개]"
adjusted_question = adjust_numbers_in_question(question)
print(adjusted_question)
