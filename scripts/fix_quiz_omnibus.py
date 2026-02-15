
import re
import os

file_path = r'c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\quizzes\templates\quizzes\quiz_take.html'

def repair_content(content):
    # 1. Consolidate fragmented {{ ... }} tags
    # This regex looks for {{ followed by anything (including newlines) until }}
    # It removes internal newlines and multiple spaces.
    def collapse_tag(match):
        tag = match.group(0)
        # Remove newlines and repeated spaces
        collapsed = " ".join(tag.split())
        # Clean up common filter spacing issues
        collapsed = collapsed.replace("| default :", "|default:")
        collapsed = collapsed.replace("| default:", "|default:")
        collapsed = collapsed.replace("|default :", "|default:")
        collapsed = collapsed.replace("| yesno :", "|yesno:")
        collapsed = collapsed.replace("| yesno:", "|yesno:")
        collapsed = collapsed.replace("|yesno :", "|yesno:")
        # Ensure no space after colon in default
        collapsed = re.sub(r'\|default:\s+', '|default:', collapsed)
        # Ensure no space after colon in yesno
        collapsed = re.sub(r'\|yesno:\s+', '|yesno:', collapsed)
        # Fix the specific "safe" split
        collapsed = collapsed.replace("| safe", "|safe")
        return collapsed

    # Fix split braces first: { { -> {{ and } } -> }}
    content = re.sub(r'\{\s+\{', '{{', content)
    content = re.sub(r'\}\s+\}', '}}', content)

    # regex for {{ ... }}
    content = re.sub(r'\{\{.*?\}\}', collapse_tag, content, flags=re.DOTALL)
    
    # 2. Consolidate fragmented {% ... %} tags
    def collapse_block(match):
        tag = match.group(0)
        collapsed = " ".join(tag.split())
        # Fix ==0 issue specifically
        collapsed = collapsed.replace("==0", " == 0 ")
        collapsed = collapsed.replace("== 0", " == 0 ")
        collapsed = collapsed.replace(" ==0", " == 0 ")
        # Clean up extra spaces inside the tag
        collapsed = collapsed.replace("{ %", "{%").replace("% }", "%}")
        return " ".join(collapsed.split())

    content = re.sub(r'\{%.*?%\}', collapse_block, content, flags=re.DOTALL)

    # 3. Targeted Fixes for the known broken areas
    
    # Fix the :root CSS variables specifically if they are still weird
    # (The generic regex above should have handled it, but let's be sure)
    
    # Fix the questions_json block specifically
    content = re.sub(r'const questions = \{\{ questions_json\|safe \}\};', 'const questions = {{ questions_json|safe }};', content)
    
    # Fix the timer div line specifically
    content = re.sub(r'<div class="quiz-timer" id="quiz-timer" \{% if quiz\.time_limit\s*==\s*0\s*%\} style="display:none" \{% endif %\}', 
                     '<div class="quiz-timer" id="quiz-timer" {% if quiz.time_limit == 0 %}style="display:none"{% endif %}', content)

    return content

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    original = content
    new_content = repair_content(content)
    
    if new_content != original:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print("SUCCESS: Quiz template repaired.")
    else:
        print("DEBUG: No changes were made (patterns might not have matched).")

except Exception as e:
    print(f"ERROR: {e}")
