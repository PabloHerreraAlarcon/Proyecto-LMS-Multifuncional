
import re

file_path = r'c:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\quizzes\templates\quizzes\quiz_take.html'

def fix_timer_syntax(content):
    # Fix 1: quiz.time_limit==0 to quiz.time_limit == 0
    # Also handle the line break
    # 'div class="quiz-timer" id="quiz-timer" {% if quiz.time_limit==0 %}style="display:none" {% endif'
    # Actually, the error might be because of ==0 without spaces.
    
    # Simple replace for string if it exists
    original_str = '{% if quiz.time_limit==0 %}'
    correct_str = '{% if quiz.time_limit == 0 %}'
    
    if original_str in content:
        content = content.replace(original_str, correct_str)
        print(f"Fixed: {original_str} -> {correct_str}")
    else:
        # Regex for variations
        # {% if quiz.time_limit==0 %}
        pattern = r'\{%\s*if\s+quiz\.time_limit\s*==\s*0\s*%\}'
        # The bad one: quiz.time_limit==0
        pattern_bad = r'\{%\s*if\s+quiz\.time_limit==0\s*%\}'
        
        matches = re.findall(pattern_bad, content)
        if matches:
            content = re.sub(pattern_bad, '{% if quiz.time_limit == 0 %}', content)
            print("Fixed variations via regex.")
            
    # Fix 2: Check for any other ==0 without spaces
    content = re.sub(r'quiz\.time_limit==0', 'quiz.time_limit == 0', content)
    
    # Fix 3: Ensure display:none block is closed on same line if possible for cleanliness, but mainly fix the spacing
    # The split tag was: 
    # {% if quiz.time_limit==0 %}style="display:none" {% endif
    # %}
    # We want: {% if quiz.time_limit == 0 %}style="display:none"{% endif %}
    
    # Multiline regex to catch the split block
    split_pattern = r'\{%\s*if\s+quiz\.time_limit\s*==\s*0\s*%\}\s*style="display:none"\s*\{%\s*endif\s+%\}\s*'
    # Actually just search for the specific broken block
    
    broken_block = 'quiz-timer" {% if quiz.time_limit==0 %}style="display:none" {% endif'
    
    # This might match across lines if we read normally? No, read() reads newlines.
    # The view_file output showed: 
    # 544:                         <div class="quiz-timer" id="quiz-timer" {% if quiz.time_limit==0 %}style="display:none" {% endif
    # 545:                             %}><i class="fas fa-clock"></i>
    
    # So there's a newline after endif
    
    # Let's target the whole div line to be safe
    # We want: <div class="quiz-timer" id="quiz-timer" {% if quiz.time_limit == 0 %}style="display:none"{% endif %}><i
    
    # We can try to replace the specific substring first
    content = content.replace('{% if quiz.time_limit==0 %}', '{% if quiz.time_limit == 0 %}')
    content = content.replace('{% if quiz.time_limit==0%}', '{% if quiz.time_limit == 0 %}')
    
    return content

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    original_content = content
    content = fix_timer_syntax(content)
    
    if content != original_content:
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print("Successfully applied syntax fixes to quiz_take.html")
    else:
        print("No changes needed or patterns did not match.")

except Exception as e:
    print(f"Error: {e}")
