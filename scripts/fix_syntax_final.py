import os

file_path = r'C:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\courses\templates\courses\lesson_detail.html'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# The problematic multiline block pattern to search for (simplified to match loosely)
target_snippet_start = '{% if current_lesson.quiz.max_questions > 0 and'
target_snippet_end = '{% endif %} </span>'

# Construct the single line replacement
replacement = '{% if current_lesson.quiz.max_questions > 0 and current_lesson.quiz.max_questions < current_lesson.quiz.questions.count %}{{ current_lesson.quiz.max_questions }}{% else %}{{ current_lesson.quiz.questions.count }}{% endif %} </span>'

# We'll search for the block. Since exact whitespace might match, let's try to locate the specific span context
context_start = '<span class="fw-bold fs-5">'
context_end = '</span>'

start_idx = content.find(context_start)
if start_idx != -1:
    # Find the closing span
    end_idx = content.find(context_end, start_idx)
    if end_idx != -1:
        # Extract the full bad block
        bad_block = content[start_idx + len(context_start):end_idx]
        
        # Check if it looks like the bad block (contains the if tag)
        if 'current_lesson.quiz.max_questions' in bad_block:
            print(f"Found bad block:\n{bad_block}")
            
            # Construct new content
            new_content = content[:start_idx + len(context_start)] + '\n                                        ' + replacement.replace(' </span>', '') + '\n                                    ' + content[end_idx:]
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(new_content)
            print("Successfully replaced with single-line version.")
        else:
            print("Found span but content didn't match expected if-block.")
            print(f"Content was: {bad_block}")
    else:
        print("Could not find closing span.")
else:
    print("Could not find opening span context.")

# Verify
with open(file_path, 'r', encoding='utf-8') as f:
    new_content = f.read()
    if replacement.strip() in new_content or 'current_lesson.quiz.questions.count %}' in new_content:
        print("Verification: Single line tag found.")
    else:
        print("Verification: Single line tag NOT found.")
