import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from courses.models import Lesson, Course

for lesson in Lesson.objects.filter(type='video'):
    print(f"Lesson ID: {lesson.id}, Title: {lesson.title}")
    print(f"Video URL: {lesson.video_url}")
    print(f"Provider: {lesson.get_video_provider()}")
    print(f"Course Strict: {lesson.module.course.is_video_strict}")
    print(f"Min Perc: {lesson.module.course.min_video_percentage}")
    print("-" * 20)
