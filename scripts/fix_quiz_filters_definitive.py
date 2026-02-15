
import os
import re

file_path = r'c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\quizzes\templates\quizzes\quiz_take.html'

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Fix: timeLimitInfo: {{ quiz.time_limit|default: 0 }}
    # Regex to catch spaces after default:
    content = re.sub(
        r'\|\s*default:\s+(\d+)',
        r'|default:\1',
        content
    )
    print("Fixed default: spacing.")

    # Fix: randomize: { { quiz.randomize_questions | yesno: "true,false" } }
    # Also fix the weird { { split brackets if present
    
    # 1. Fix split brackets first
    content = re.sub(r'\{\s+\{', '{{', content)
    content = re.sub(r'\}\s+\}', '}}', content)
    
    # 2. Fix spaces around pipe and colon in yesno filter
    # Pattern: | yesno: "true,false"
    content = re.sub(
        r'\|\s*yesno:\s+"([^"]+)"',
        r'|yesno:"\1"',
        content
    )
    print("Fixed yesno: spacing.")
    
    # 3. Double check the specific line
    if 'timeLimitInfo: {{ quiz.time_limit|default: 0 }}' in content:
        content = content.replace('timeLimitInfo: {{ quiz.time_limit|default: 0 }}', 'timeLimitInfo: {{ quiz.time_limit|default:0 }}')
        print("Fixed timeLimitInfo manually.")

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Successfully applied definitive fixes to filter arguments in quiz_take.html")

except Exception as e:
    print(f"Error: {e}")
