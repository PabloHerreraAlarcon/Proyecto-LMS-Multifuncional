import os
import sys
import django
from datetime import timedelta

# Add project root to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from courses.models import Lesson
import yt_dlp

def get_video_duration(url):
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
        'skip_download': True,
        'socket_timeout': 10,
    }
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return info.get('duration') # in seconds
    except Exception as e:
        print(f"Error fetching duration for {url}: {e}")
        return None

def main():
    print("Starting duration update...")
    lessons = Lesson.objects.filter(type='video').exclude(video_url__isnull=True).exclude(video_url='')
    print(f"Found {lessons.count()} total video lessons.")
    
    # Filter those without duration or force update? 
    # Let's update all that don't have it, or force if requested.
    # For now, just those without duration.
    lessons_to_update = lessons.filter(duration__isnull=True)
    print(f"Found {lessons_to_update.count()} lessons needing duration update.")

    if lessons_to_update.count() == 0:
        print("No lessons to update.")
        return

    updated_count = 0
    for lesson in lessons_to_update:
        print(f"Processing: {lesson.title} ({lesson.video_url})")
        if not lesson.video_url:
            continue
            
        duration_seconds = get_video_duration(lesson.video_url)
        
        if duration_seconds:
            lesson.duration = timedelta(seconds=duration_seconds)
            lesson.save()
            print(f"Updated duration: {lesson.duration}")
            updated_count += 1
        else:
            print("Could not fetch duration.")
            
    print(f"Finished. Updated {updated_count} lessons.")

if __name__ == '__main__':
    main()
