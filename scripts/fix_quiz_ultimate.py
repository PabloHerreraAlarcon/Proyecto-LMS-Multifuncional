
import os
import re

file_path = r'c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\quizzes\templates\quizzes\quiz_take.html'

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Fix Split Timer Block
    # Look for the timer div with the split if tag
    # Use loose regex to catch the split
    timer_pattern = r'<div class="quiz-timer" id="quiz-timer"[^>]*?{% endif\s*?%}>'
    # Use re.DOTALL to match across newlines
    
    # Actually, let's be more specific to avoid false positives
    # The bad block is: <div ... {% if ... %}... {% endif \n %}>
    
    clean_timer = '<div class="quiz-timer" id="quiz-timer" {% if quiz.time_limit == 0 %}style="display:none"{% endif %}>'
    
    # We will try to find the specific bad substring first
    if 'id="quiz-timer" {% if quiz.time_limit == 0 %}style="display:none" {% endif' in content:
        # It seems the newline is after endif
        # Let's simple check if we can replace the weird sequence
        content = re.sub(
            r'id="quiz-timer"\s*{%\s*if\s+quiz.time_limit\s*==\s*0\s*%}\s*style="display:none"\s*{%\s*endif\s*.*?%}>',
            'id="quiz-timer" {% if quiz.time_limit == 0 %}style="display:none"{% endif %}>',
            content,
            flags=re.DOTALL
        )
        print("Fixed split timer block.")

    # 2. Fix JS Questions Variable (Split)
    # const questions = {{ questions_json| safe
    # }};
    js_questions_pattern = r'const questions = \{\{\s*questions_json\|\s*safe\s*\}\};'
    # If it's split:
    content = re.sub(
        r'const questions = \{\{\s*questions_json\|\s*safe\s*\n\s*\}\};',
        'const questions = {{ questions_json| safe }};',
        content,
        flags=re.DOTALL
    )
    print("Fixed JS questions variable.")

    # 3. Fix JS Randomize Config (Spaces in brackets)
    # randomize: { { quiz.randomize_questions | yesno: "true,false" } },
    content = re.sub(
        r'randomize:\s*\{\s*\{\s*quiz\.randomize_questions',
        'randomize: {{ quiz.randomize_questions',
        content
    )
    print("Fixed JS randomize config.")

    # 4. Manual check for quiz.time_limit being split if regex failed
    # If we still have the split block, try a simpler replace string that matches Step 878 view
    bad_string_part1 = 'id="quiz-timer" {% if quiz.time_limit == 0 %}style="display:none" {% endif'
    # Check if this exists and followed by newline and %}>
    if bad_string_part1 in content:
        # Find index
        idx = content.find(bad_string_part1)
        # Look ahead
        rest = content[idx+len(bad_string_part1):idx+len(bad_string_part1)+30]
        if '%}>' in rest:
            print("Found split block via string search, manually patching...")
            # We construct the exact bad string to replace
            end_match = rest.find('%}>') + 3
            bad_full = content[idx:idx+len(bad_string_part1)+end_match]
            content = content.replace(bad_full, 'id="quiz-timer" {% if quiz.time_limit == 0 %}style="display:none"{% endif %}>')

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Successfully applied Ultimate fixes to quiz_take.html")

except Exception as e:
    print(f"Error: {e}")
