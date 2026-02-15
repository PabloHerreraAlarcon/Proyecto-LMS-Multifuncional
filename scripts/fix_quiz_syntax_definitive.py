
import os
import re

file_path = r'c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\quizzes\templates\quizzes\quiz_take.html'

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Fix the specific syntax error: {% if quiz.time_limit==0 %}
    # We want to replace it with {% if quiz.time_limit == 0 %}
    
    # Use regex to be flexible with whitespace
    # Pattern: {% if quiz.time_limit==0 %}
    # Replacement: {% if quiz.time_limit == 0 %}
    
    pattern = r'{%\s*if\s+quiz\.time_limit\s*==\s*0\s*%}'
    replacement = '{% if quiz.time_limit == 0 %}'
    
    if re.search(pattern, content):
        content = re.sub(pattern, replacement, content)
        print("Fixed quiz.time_limit==0 syntax error.")
    else:
        print("Could not find the specific syntax error pattern using regex.")
        # Fallback to simple replace if regex fails due to spacing weirdness
        if 'quiz.time_limit==0' in content:
            content = content.replace('quiz.time_limit==0', 'quiz.time_limit == 0')
            print("Fixed quiz.time_limit==0 using simple replace.")
        else:
             print("Could not find 'quiz.time_limit==0' string either.")

    # Also clean up the potential split line issue if present
    # <div ... {% if quiz.time_limit == 0 %}...
    #         %}>
    # Ideally we join this into one line if it looks weird? 
    # But let's just make sure the spacing is correct in the tag first.

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Successfully applied definitive fixes to quiz_take.html")

except Exception as e:
    print(f"Error: {e}")
