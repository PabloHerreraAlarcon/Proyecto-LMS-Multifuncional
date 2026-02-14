from django.utils import timezone
from datetime import timedelta
from .models import LessonProgress, Enrollment, Lesson

def get_annotated_course_structure(course, user):
    """
    Returns a list of modules with lessons annotated with completion and lock status.
    Efficiently handles database queries.
    """
    modules = list(course.modules.all().prefetch_related('lessons'))
    
    # 1. Get User Progress (Efficiently)
    completed_lesson_ids = set()
    enrollment = None
    if user.is_authenticated:
        completed_lesson_ids = set(LessonProgress.objects.filter(
            user=user, 
            completed=True, 
            lesson__module__course=course
        ).values_list('lesson_id', flat=True))
        
        enrollment = Enrollment.objects.filter(user=user, course=course).first()

    now = timezone.now()
    previous_module_completed = True
    
    for module in modules:
        # --- Module Level Locking ---
        module.is_locked_sequential = False
        if course.is_sequential and not previous_module_completed:
             module.is_locked_sequential = True
        
        module_completed = True
        lessons = list(module.lessons.all())
        
        if not lessons:
             module_completed = True
        else:
            previous_lesson_completed = True
            for lesson in lessons:
                # --- Lesson Completion ---
                is_completed = lesson.id in completed_lesson_ids
                lesson.is_completed_status = is_completed
                
                if not is_completed:
                    module_completed = False
                
                # --- Lesson Locking (Sequential) ---
                lesson.is_locked_sequential = False
                if module.is_locked_sequential:
                    lesson.is_locked_sequential = True
                elif course.is_sequential:
                    if not previous_lesson_completed:
                        lesson.is_locked_sequential = True
                    
                    if not is_completed:
                        previous_lesson_completed = False
                
                # --- Lesson Locking (Date/Drip) ---
                lesson.is_locked_date = False
                if lesson.release_date and now < lesson.release_date:
                    lesson.is_locked_date = True
                elif lesson.days_after_enrollment and enrollment:
                    unlock_date = enrollment.date_enrolled + timedelta(days=lesson.days_after_enrollment)
                    if now < unlock_date:
                         lesson.is_locked_date = True
                
                # Combined lock status
                lesson.is_locked = lesson.is_locked_sequential or lesson.is_locked_date

        module.is_completed_status = module_completed
        previous_module_completed = module_completed
        
    return modules
