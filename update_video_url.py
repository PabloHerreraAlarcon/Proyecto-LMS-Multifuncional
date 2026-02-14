import os
import django
import sys

# Setup Django Environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from courses.models import Lesson

def update_lesson_video():
    print("Searching for ALL lessons matching 'Cápsula 1'...")
    # Search for any lesson starting with "Cápsula 1" or containing it
    lessons = Lesson.objects.filter(title__icontains="Cápsula 1")
    
    public_url = "https://www.youtube.com/watch?v=UsRP4I9SpxA"
    
    count = 0
    for lesson in lessons:
        print(f"Found: [ID: {lesson.id}] {lesson.title}")
        print(f"   - Old URL: {lesson.video_url}")
        lesson.video_url = public_url
        lesson.save()
        print(f"   - New URL: {lesson.video_url}")
        count += 1
        
    print(f"Updated {count} lessons.")

if __name__ == '__main__':
    update_lesson_video()
