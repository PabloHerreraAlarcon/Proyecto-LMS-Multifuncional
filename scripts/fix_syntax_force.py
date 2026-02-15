
import os

file_path = r'C:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\courses\templates\courses\lesson_detail.html'

try:
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Define the problematic block (newline normalization might be needed)
    # matching the spacing we saw in view_file
    
    # We will try to find a unique substring that captures the error and replace it
    
    old_snippet = """{% if current_lesson.quiz.max_questions > 0 and
                                        current_lesson.quiz.max_questions < current_lesson.quiz.questions.count %}{{
                                            current_lesson.quiz.max_questions }}{% else %}{{
                                            current_lesson.quiz.questions.count }}{% endif %}"""
                                            
    new_snippet = """{% if current_lesson.quiz.max_questions > 0 and current_lesson.quiz.max_questions < current_lesson.quiz.questions.count %}{{ current_lesson.quiz.max_questions }}{% else %}{{ current_lesson.quiz.questions.count }}{% endif %}"""

    if old_snippet in content:
        new_content = content.replace(old_snippet, new_snippet)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print("Successfully replaced content.")
    else:
        # Fallback: try normalizing whitespaces if exact match fails
        print("Exact match not found. Trying flexible replacement...")
        import re
        # Regex to match the if block spanning multiple lines
        pattern = re.compile(r'{%\s*if current_lesson\.quiz\.max_questions > 0 and\s+current_lesson\.quiz\.max_questions < current_lesson\.quiz\.questions\.count\s*%}\{\{\s*current_lesson\.quiz\.max_questions\s*\}\}\{%\s*else\s*%}\{\{\s*current_lesson\.quiz\.questions\.count\s*\}\}\{%\s*endif\s*%}', re.DOTALL)
        
        if pattern.search(content):
            new_content = pattern.sub(new_snippet, content)
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            print("Successfully replaced content using regex.")
        else:
            print("Could not find the problematic block to replace.")

except Exception as e:
    print(f"Error: {e}")
