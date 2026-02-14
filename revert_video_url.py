import os
import django
import sys

# Setup Django Environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from courses.models import Lesson

def revert_lesson_video():
    print("Reverting 'Cápsula 1' to original video...")
    lessons = Lesson.objects.filter(title__icontains="Cápsula 1")
    
    # Original URL found in logs
    original_url = "https://youtu.be/7nyElgLrUv8"
    
    for lesson in lessons:
        print(f"Updating: {lesson.title}")
        lesson.video_url = original_url
        lesson.save()
        print(f"   -> Reverted to: {lesson.video_url}")

if __name__ == '__main__':
    revert_lesson_video()
