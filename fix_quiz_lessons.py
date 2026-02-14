import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from courses.models import Lesson

def fix_quizzes():
    # Find quizzes with video URLs
    # We check for not None and not empty string
    quizzes_with_video = Lesson.objects.filter(type='quiz').exclude(video_url__isnull=True).exclude(video_url__exact='')
    
    count = quizzes_with_video.count()
    print(f"Found {count} quiz lessons with video URLs.")
    
    if count > 0:
        for q in quizzes_with_video:
            print(f"Cleaning video from: {q.title} (Current: {q.video_url})")
            q.video_url = "" # Or None, verify model field definition. Usually blank=True implies empty string or None.
            # safe to set to empty string for CharField/URLField
            q.save()
        print("Successfully cleared video URLs from quizzes.")
    else:
        print("No quizzes needed fixing.")

if __name__ == "__main__":
    fix_quizzes()
