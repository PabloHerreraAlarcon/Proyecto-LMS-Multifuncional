import os

file_path = r'C:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\courses\templates\courses\lesson_detail.html'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# The exact problematic block as identified in logs and view_file
problematic_block = """                                        {% if current_lesson.quiz.max_questions > 0 and
                                        current_lesson.quiz.max_questions < current_lesson.quiz.questions.count %}{{
                                            current_lesson.quiz.max_questions }}{% else %}{{
                                            current_lesson.quiz.questions.count }}{% endif %}"""

# The clean replacement
replacement_block = """                                        {% if current_lesson.quiz.max_questions > 0 and current_lesson.quiz.max_questions < current_lesson.quiz.questions.count %}{{ current_lesson.quiz.max_questions }}{% else %}{{ current_lesson.quiz.questions.count }}{% endif %}"""

if problematic_block in content:
    new_content = content.replace(problematic_block, replacement_block)
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(new_content)
    print("Successfully replaced the problematic block.")
else:
    print("Problematic block NOT found. Attempting regex/loose match...")
    # Fallback to a loose match if exact string doesn't match due to invisible chars
    import re
    # Pattern to match the multiline tag structure loosely
    pattern = re.compile(r'\{%\s+if current_lesson\.quiz\.max_questions > 0 and\s+current_lesson\.quiz\.max_questions < current_lesson\.quiz\.questions\.count\s+%\}\s*\{\{\s+current_lesson\.quiz\.max_questions\s+\}\}\s*\{%\s+else\s+%\}\s*\{\{\s+current_lesson\.quiz\.questions\.count\s+\}\}\s*\{%\s+endif\s+%\}', re.DOTALL)
    
    match = pattern.search(content)
    if match:
        print("Found block using regex.")
        new_content = pattern.sub("{% if current_lesson.quiz.max_questions > 0 and current_lesson.quiz.max_questions < current_lesson.quiz.questions.count %}{{ current_lesson.quiz.max_questions }}{% else %}{{ current_lesson.quiz.questions.count }}{% endif %}", content)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print("Replaced using regex.")
    else:
        print("Could not find the block with exact string OR regex.")
