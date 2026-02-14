import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mi_propio_tutor.settings')
django.setup()

from quizzes.models import Question

print("Inspecting Question Types...")
for q in Question.objects.all():
    print(f"ID: {q.id} | Text: {q.text[:50]}... | Type: {q.question_type}")
