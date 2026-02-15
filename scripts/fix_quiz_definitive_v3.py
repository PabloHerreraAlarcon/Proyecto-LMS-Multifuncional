
import os
import re

file_path = r'c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\quizzes\templates\quizzes\quiz_take.html'

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Fix Timer Block (Split and Spacing)
    # Pattern: <div ... id="quiz-timer" ... > (spanning lines)
    # We want to replace everything from <div ... id="quiz-timer" ... to ... > with the clean version
    
    # We look for the start
    start_marker = '<div class="quiz-timer" id="quiz-timer"'
    if start_marker in content:
        start_idx = content.find(start_marker)
        # Find the closing > of this div tag. It might be far ahead if split.
        # We assume the tag ends with > and contains {% endif ... %}
        # Let's search for the first > after start_idx that follows 'endif' or just look for the messy pattern
        
        # Robust regex for the whole tag:
        # <div class="quiz-timer" id="quiz-timer"\s*{%\s*if\s+quiz\.time_limit\s*==\s*0\s*%}\s*style="display:none"\s*{%\s*endif\s*\n*\s*%}>
        
        # Actually, let's just find the substring manually to be safe about what we are replacing
        # based on the latest file view:
        # <div class="quiz-timer" id="quiz-timer" {% if quiz.time_limit==0 %}style="display:none" {% endif\n                            %}>
        
        # We will regex replace slightly loosely to catch variations
        pattern_timer = r'<div class="quiz-timer" id="quiz-timer"[\s\S]*?%}>'
        # Replacement
        clean_timer = '<div class="quiz-timer" id="quiz-timer" {% if quiz.time_limit == 0 %}style="display:none"{% endif %}>'
        
        # Check if we match
        match = re.search(pattern_timer, content)
        if match:
             print("Found timer block, replacing...")
             content = content.replace(match.group(0), clean_timer)
        else:
             print("Timer block regex didn't match, checking for existing clean version or other variations.")
             
    # 2. Fix JS Questions (Split)
    # const questions = {{ questions_json| safe \n    }};
    # or similar
    pattern_js = r'const questions = \{\{\s*questions_json\|\s*safe\s*[\n\r]+\s*\}\};'
    match_js = re.search(pattern_js, content)
    if match_js:
        print("Found split JS questions, replacing...")
        content = content.replace(match_js.group(0), 'const questions = {{ questions_json| safe }};')
        
    # 3. Fix JS Questions if it is just missing the closing brackets properly on same line (another variation)
    # const questions = {{ questions_json| safe \n    }; -> This is invalid JS syntax }};
    pattern_js_2 = r'const questions = \{\{\s*questions_json\|\s*safe\s*[\n\r]+\s*\};'
    match_js_2 = re.search(pattern_js_2, content)
    if match_js_2:
        print("Found malformed JS questions (missing closing brace), replacing...")
        content = content.replace(match_js_2.group(0), 'const questions = {{ questions_json| safe }};')

    # 4. Fix "randomize" JS if split or spacing bad
    # randomize: { { quiz.randomize_questions ...
    pattern_rand = r'randomize:\s*\{\s*\{\s*quiz\.randomize_questions'
    if re.search(pattern_rand, content):
        content = re.sub(pattern_rand, 'randomize: {{ quiz.randomize_questions', content)
        print("Fixed randomize opening braces")
        
    # Fix the filter spacing if bad
    content = content.replace('|yesno :"true,false"', '|yesno:"true,false"')
    content = content.replace('| yesno: "true,false"', '|yesno:"true,false"')

    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Successfully applied v3 fixes to quiz_take.html")

except Exception as e:
    print(f"Error: {e}")
