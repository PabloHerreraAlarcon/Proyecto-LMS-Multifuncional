
import os
import re

file_path = r'C:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\quizzes\templates\quizzes\quiz_result.html'

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Fix {{ forloop.counter ... }} 
    pattern1 = r'\{\{\s*forloop\.counter\s*\r?\n\s*\}\}'
    replacement1 = '{{ forloop.counter }}'
    content = re.sub(pattern1, replacement1, content)

    # 2. Fix {% if ... and ... %}
    pattern2 = r'\{%\s*if\s+result\.question\.question_type\s*!=\s*\'short_answer\'\s+and\s+result\.question\.question_type\s*!=\s*\r?\n\s*\'open_ended\'\s*%\}'
    replacement2 = "{% if result.question.question_type != 'short_answer' and result.question.question_type != 'open_ended' %}"
    content = re.sub(pattern2, replacement2, content)

    # 3. Fix {% if ... or ... %}
    pattern3 = r'\{%\s*if\s+result\.question\.question_type\s*==\s*\'short_answer\'\s+or\s*\r?\n\s*result\.question\.question_type\s*==\s*\'open_ended\'\s*%\}'
    replacement3 = "{% if result.question.question_type == 'short_answer' or result.question.question_type == 'open_ended' %}"
    content = re.sub(pattern3, replacement3, content)

    with open(file_path, 'w', encoding='utf-8', newline='') as f:
        f.write(content)
    print("Successfully fixed split tags in quiz_result.html")

except Exception as e:
    print(f"Error: {e}")
