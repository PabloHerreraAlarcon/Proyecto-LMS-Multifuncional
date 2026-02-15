
import os

file_path = r'c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\quizzes\templates\quizzes\quiz_take.html'

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()

    new_lines = []
    i = 0
    while i < len(lines):
        line = lines[i]
        # Look for the specific split endif line
        # Line 501 ends with "{% endif" (stripped)
        # Line 502 starts with "%}>" (stripped)
        
        stripped = line.strip()
        if 'id="quiz-timer"' in line and '{% endif' in line and not line.strip().endswith('%}>') and not line.strip().endswith('%}'):
           # Check next line
           if i + 1 < len(lines):
               next_line = lines[i+1]
               if next_line.strip().startswith('%}>') or next_line.strip().startswith('%}'):
                   # Join them
                   combined = line.rstrip() + " " + next_line.lstrip()
                   # Ensure correct spacing for %}>
                   # It likely looks like: ... {% endif %>
                   # We want: ... {% endif %}>
                   
                   # Actually, let's just reconstruct the line perfectly
                   # <div class="quiz-timer" id="quiz-timer" {% if quiz.time_limit == 0 %}style="display:none"{% endif %}>
                   
                   # Extract indentation
                   indent = line[:line.find('<')]
                   
                   fixed_line = indent + '<div class="quiz-timer" id="quiz-timer" {% if quiz.time_limit == 0 %}style="display:none"{% endif %}>\n'
                   new_lines.append(fixed_line)
                   i += 2 # Skip next line
                   print(f"Joined lines {i} and {i+1} into: {fixed_line.strip()}")
                   continue
        
        # Also check the JS questions split
        # const questions = {{ questions_json| safe
        if 'const questions =' in line and 'safe' in line and not line.strip().endswith('}};'):
             if i + 1 < len(lines):
                 next_line = lines[i+1]
                 if next_line.strip().startswith('}};'):
                     combined = line.rstrip() + " " + next_line.lstrip()
                     new_lines.append(combined + '\n')
                     i += 2
                     print("Joined split JS questions line")
                     continue

        new_lines.append(line)
        i += 1

    with open(file_path, 'w', encoding='utf-8') as f:
        f.writelines(new_lines)
    print("Successfully joined split lines in quiz_take.html")

except Exception as e:
    print(f"Error: {e}")
