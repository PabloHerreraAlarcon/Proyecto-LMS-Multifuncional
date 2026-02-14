import os
import django
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from courses.models import Lesson

try:
    lessons = Lesson.objects.filter(title__icontains="Verifica tu Aprendizaje: Cápsula 1")
    print(f"Found {lessons.count()} specific lessons.")
    for l in lessons:
        print(f"ID: {l.id} | Title: {l.title} | Type: {l.type} | Video: '{l.video_url}'")
    
    # Check all "Verifica" lessons
    quizzes = Lesson.objects.filter(title__icontains="Verifica")
    print(f"\n--- Checking {quizzes.count()} Quiz Lessons ---")
    for q in quizzes:
        print(f"- {q.title} | Type: {q.type} | Video: '{q.video_url}'")

except Lesson.DoesNotExist:
    print("Lesson not found.")
except Exception as e:
    print(f"Error: {e}")
