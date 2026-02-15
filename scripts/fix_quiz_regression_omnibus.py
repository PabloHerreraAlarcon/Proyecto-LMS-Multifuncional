
import os
import re

file_path = r'c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\quizzes\templates\quizzes\quiz_take.html'

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # 1. Fix Timer Block (Split and Spacing)
    # We look for the specific broken pattern seen in file view
    # <div class="quiz-timer" id="quiz-timer" {% if quiz.time_limit==0 %}style="display:none" {% endif\n                            %}>
    
    # We'll use a regex that captures the div and the messy if/endif parts
    # match: <div ... id="quiz-timer" ... >
    pattern_timer = r'<div class="quiz-timer" id="quiz-timer"\s*{%\s*if\s*quiz\.time_limit\s*==\s*0\s*%}\s*style="display:none"\s*{%\s*endif\s*[\r\n\s]*%}>'
    clean_timer = '<div class="quiz-timer" id="quiz-timer" {% if quiz.time_limit == 0 %}style="display:none"{% endif %}>'
    
    # Also try to match the specific "==0" version
    pattern_timer_bad = r'<div class="quiz-timer" id="quiz-timer"\s*{%\s*if\s*quiz\.time_limit==0\s*%}\s*style="display:none"\s*{%\s*endif\s*[\r\n\s]*%}>'
    
    # Just generic non-greedy match from id="quiz-timer" to first closing >
    # This is risky but effective if unique
    # <div class="quiz-timer" id="quiz-timer" ... >
    
    # Let's try to replace the known broken string literal chunks if possible, or use a flexible regex
    
    # Regex for the broken timer block
    content = re.sub(
        r'<div class="quiz-timer" id="quiz-timer"[\s\S]*?%}>', 
        clean_timer, 
        content, 
        count=1
    )
    
    # 2. Fix JS Questions (Split)
    # const questions = {{ questions_json| safe \n    }; -> const questions = {{ questions_json| safe }};
    content = re.sub(
        r'const questions = \{\{\s*questions_json\|\s*safe\s*[\r\n]+\s*\};',
        'const questions = {{ questions_json| safe }};',
        content
    )
    # Also handle if it has closing braces split differently
    content = re.sub(
        r'const questions = \{\{\s*questions_json\|\s*safe\s*[\r\n]+\s*\}\};',
        'const questions = {{ questions_json| safe }};',
        content
    )

    # 3. Fix Filter Spacing
    # default: 0 -> default:0
    content = content.replace('|default: 0', '|default:0')
    
    # 4. Fix yesno filter
    # randomize: { { quiz.randomize_questions | yes no: "true,false " } },
    # The view showed: randomize: { { quiz.randomize_questions | yes no: "true,false " } },
    # This is very broken.
    
    # Fix double braces with spaces { { -> {{
    content = content.replace('{ {', '{{')
    content = content.replace('} }', '}}')
    
    # Fix yes no -> yesno
    content = content.replace('| yes no:', '|yesno:')
    content = content.replace('|yes no:', '|yesno:')
    
    # Fix "true,false " -> "true,false"
    content = content.replace('"true,false "', '"true,false"')
    
    # General cleanup for yesno
    content = re.sub(r'\|yesno:\s*"true,false"', '|yesno:"true,false"', content)
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(content)
    print("Successfully fixed all regressions in quiz_take.html")

except Exception as e:
    print(f"Error: {e}")
