
import re

file_path = r"C:\Users\pablo_f7q\OneDrive\OneDrive - INACAP\Documentos\Proyecto-LMS-Multifuncional\courses\templates\courses\lesson_detail_v3.html"

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# Fix specific split tags
# 1. show_final_grade and not current_lesson.quiz.show_percentage
content = re.sub(
    r'{%\s*if\s+request\.user\.is_staff\s+and\s+not\s+current_lesson\.quiz\.show_final_grade\s+and\s+not\s*\n\s*current_lesson\.quiz\.show_percentage\s*%}',
    r'{% if request.user.is_staff and not current_lesson.quiz.show_final_grade and not current_lesson.quiz.show_percentage %}',
    content
)

# 2. attempt status badge else
content = re.sub(
    r'{%\s*if\s+attempt\.passed\s*%}<i class="fas fa-check-circle"></i> ¡Aprobado!{%\s*else\s*\n\s*%\s*<i class="fas fa-times-circle"></i> Reprobado{%\s*endif\s*%}',
    r'{% if attempt.passed %}<i class="fas fa-check-circle"></i> ¡Aprobado!{% else %}<i class="fas fa-times-circle"></i> Reprobado{% endif %}',
    content
)

# 3. Obtenido el {{ ... }}
content = re.sub(
    r'Obtenido el {{\s*\n\s*attempt\.timestamp\|date:"d M, Y H:i"\s*}}',
    r'Obtenido el {{ attempt.timestamp|date:"d M, Y H:i" }}',
    content
)

# 4. display_questions_count
content = re.sub(
    r'{{\s*display_questions_count\s*\n\s*}}',
    r'{{ display_questions_count }}',
    content
)

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Plantilla corregida con éxito.")
