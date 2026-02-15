
import os

file_path = r'c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\quizzes\templates\quizzes\quiz_take.html'

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    new_lines = []
    fixed = False
    for line in lines:
        # Match the specific bad line
        # <div class="quiz-timer" id="quiz-timer" {% if quiz.time_limit==0 %}style="display:none" {% endif
        if 'id="quiz-timer"' in line and 'quiz.time_limit==0' in line:
            # Replace with corrected version, also try to consolidate if possible, but let's stick to safe replacement of the bad part
            # The bad part is 'quiz.time_limit==0' -> needs 'quiz.time_limit == 0'
            new_line = line.replace('quiz.time_limit==0', 'quiz.time_limit == 0')
            new_lines.append(new_line)
            fixed = True
            print(f"Fixed line: {line.strip()} -> {new_line.strip()}")
        else:
            new_lines.append(line)

    if fixed:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.writelines(new_lines)
        print("Successfully applied final spacing fix to quiz_take.html")
    else:
        print("Pattern not found, no changes made.")

except Exception as e:
    print(f"Error: {e}")
