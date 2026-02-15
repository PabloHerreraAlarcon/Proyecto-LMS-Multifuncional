
import os
import re

file_path = r'c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\quizzes\templates\quizzes\quiz_take.html'

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Fix default: 0 -> default:0
    if '|default: 0' in content:
        content = content.replace('|default: 0', '|default:0')
        print("Fixed default: 0 spacing.")
    
    # Fix any other default: space
    content = re.sub(r'\|default:\s+(\d+)', r'|default:\1', content)
    
    # Verify the timer block is still good
    if '{% if quiz.time_limit == 0 %}' not in content and '{% if quiz.time_limit==0 %}' not in content:
        print("WARNING: Timer block might be missing or different.")
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Successfully applied final cleanup to quiz_take.html")

except Exception as e:
    print(f"Error: {e}")
