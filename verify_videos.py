import os
import django
import sys

sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from courses.models import Lesson

def verify():
    # Count lessons with video_url
    total_videos = Lesson.objects.exclude(video_url='').count()
    print(f"Total Lessons with Video URL: {total_videos}")
    
    # Check for Genially
    genially_count = Lesson.objects.filter(video_url__contains='genially').count()
    print(f"Genially Videos: {genially_count}")
    
    # Check specific lesson title
    # Note: encoding might be an issue in title matching if special chars exist
    # 'Cápsula 1: Cómo Controlar el Nivel de Aceite del Motor'
    # 'Cpsula' because of utf-8? Let's try broad match
    lessons = Lesson.objects.filter(title__contains='Aceite')
    print(f"Lessons matching 'Aceite': {lessons.count()}")
    for l in lessons:
        print(f"- {l.title}: {l.video_url} ({l.type})")
        
    # Check Youtube
    youtube_count = Lesson.objects.filter(video_url__contains='youtube').count()
    print(f"Youtube Videos: {youtube_count}")

if __name__ == '__main__':
    verify()
