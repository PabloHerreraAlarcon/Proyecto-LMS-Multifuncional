from django.shortcuts import render

from django.shortcuts import render, get_object_or_404
from django.views.generic import ListView, DetailView, View, TemplateView
from django.contrib.auth.mixins import UserPassesTestMixin, LoginRequiredMixin
from django.utils import timezone
from datetime import timedelta
from .models import Course, Lesson, Module, Enrollment
from .services import get_annotated_course_structure

class CourseListView(ListView):
    model = Course
    template_name = 'courses/course_list.html'

class CourseDetailView(DetailView):
    model = Course
    template_name = 'courses/course_detail.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        course = self.object
        user = self.request.user
        
        # --- Sequential Locking Logic ---
        modules = get_annotated_course_structure(course, user)
        context['modules'] = modules
        
        # Find the first lesson to link the "Start/Continue" button
        first_lesson = None
        # Find first lesson of first UNLOCKED module that is NOT completed
        for m in modules:
            if not m.is_locked_sequential:
                for l in m.lessons.all():
                    if not l.is_completed_status: # Annotated by service
                        first_lesson = l
                        break
            if first_lesson: break
            
        # Fallback to very first lesson if everything is completed or weird state
        if not first_lesson and modules and modules[0].lessons.all():
             first_lesson = modules[0].lessons.first()

        context['first_lesson'] = first_lesson
        return context

class CourseBuilderView(LoginRequiredMixin, UserPassesTestMixin, TemplateView):
    template_name = 'courses/course_builder.html'
    
    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_superuser

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        course = get_object_or_404(Course, slug=self.kwargs['course_slug'])
        context['course'] = course
        return context


class LessonDetailView(View):
    def get(self, request, course_slug, lesson_id):
        from quizzes.models import QuizAttempt
        
        course = get_object_or_404(Course, slug=course_slug)
        lesson = get_object_or_404(Lesson, id=lesson_id)
        
        # --- Get Annotated Structure ---
        modules = get_annotated_course_structure(course, request.user)
        
        # Find current lesson in annotated structure to check locks
        annotated_lesson = None
        all_lessons = []
        for m in modules:
            for l in m.lessons.all():
                all_lessons.append(l)
                if l.id == lesson.id:
                    annotated_lesson = l

        # --- Check Lock Status ---
        is_locked = False
        lock_message = ""
        lock_date = None
        
        if annotated_lesson:
            # Sync lock status from service
            is_locked = annotated_lesson.is_locked
            if is_locked:
                if annotated_lesson.is_locked_sequential:
                     lock_message = "Debes completar las lecciones anteriores."
                elif annotated_lesson.is_locked_date:
                     # Re-calculate date message if needed, or services could provide it
                     # For now, simplistic message
                     lock_message = "Contenido restringido por fecha."
                     if lesson.release_date and timezone.now() < lesson.release_date:
                          lock_date = lesson.release_date
                          
            # Supervisor Mode Bypass
            if is_locked and getattr(request.user, 'is_staff', False) and request.GET.get('supervisor_active') == 'true':
                is_locked = False
                lock_message = ""
                annotated_lesson.is_locked = False
        
        # Find previous/next based on flattened list
        current_index = -1
        for i, l in enumerate(all_lessons):
            if l.id == lesson.id:
                current_index = i
                break
        
        previous_lesson = all_lessons[current_index - 1] if current_index > 0 else None
        next_lesson = all_lessons[current_index + 1] if current_index < len(all_lessons) - 1 else None

        # Check if there's a quiz attempt to display
        attempt = None
        attempt_id = request.GET.get('attempt')
        if attempt_id and request.user.is_authenticated and lesson.type == 'quiz' and lesson.quiz:
            try:
                attempt = QuizAttempt.objects.get(id=attempt_id, user=request.user, quiz=lesson.quiz)
            except QuizAttempt.DoesNotExist:
                pass

        # Get previous attempts if this is a quiz lesson
        previous_attempts = []
        if request.user.is_authenticated and lesson.type == 'quiz' and lesson.quiz:
            previous_attempts = QuizAttempt.objects.filter(
                user=request.user,
                quiz=lesson.quiz
            ).order_by('-timestamp')
        
        if request.user.is_authenticated:
            # Check for existing progress
            current_lesson_completed = LessonProgress.objects.filter(
                user=request.user, 
                lesson=lesson, 
                completed=True
            ).exists()

            # --- Retroactive Fix: If not marked complete but has passed quiz, fix it ---
            if not current_lesson_completed and lesson.type == 'quiz' and lesson.quiz:
                has_passed = QuizAttempt.objects.filter(
                    user=request.user,
                    quiz=lesson.quiz,
                    passed=True
                ).exists()
                
                if has_passed:
                    LessonProgress.objects.update_or_create(
                        user=request.user,
                        lesson=lesson,
                        defaults={'completed': True, 'completed_at': timezone.now()}
                    )
                    current_lesson_completed = True
        else:
            current_lesson_completed = False

        video_provider = lesson.get_video_provider()
        show_video_requirement = bool(
            lesson.video_url and 
            video_provider == 'youtube' and 
            course.min_video_percentage > 0
        )

        context = {
            'course': course,
            'modules': modules, # Pass annotated modules for sidebar
            'current_lesson': lesson,
            'current_lesson_completed': current_lesson_completed,
            'previous_lesson': previous_lesson,
            'next_lesson': next_lesson,
            'attempt': attempt,
            'previous_attempts': previous_attempts,
            'user_progress': course.get_user_progress(request.user),
            'lesson_is_locked': is_locked,
            'lock_message': lock_message,
            'lock_date': lock_date,
            'video_provider': video_provider,
            'show_video_requirement': show_video_requirement,
        }

        # --- Dynamic Question Count Logic (Bypassing Template Parser Issues) ---
        if lesson.type == 'quiz' and lesson.quiz:
            q_count = lesson.quiz.questions.count()
            d_count = q_count
            if lesson.quiz.max_questions and 0 < lesson.quiz.max_questions < q_count:
                d_count = lesson.quiz.max_questions
            context['display_questions_count'] = d_count
            context['quiz_pass_mark'] = lesson.quiz.pass_mark
            
            # Additional metrics for results display
            if attempt:
                # Use attempt associated questions if available, else all quiz questions
                qs = attempt.questions.all() if attempt.questions.exists() else lesson.quiz.questions.all()
                total_q = qs.count()
                correct_q = 0
                for q in qs:
                    u_answers = attempt.user_answers.filter(question=q)
                    if q.question_type in ('single', 'multiple', 'true_false'):
                        c_ids = set(q.answers.filter(is_correct=True).values_list('id', flat=True))
                        s_ids = set(u_answers.values_list('selected_answer_id', flat=True))
                        s_ids.discard(None)
                        if c_ids and s_ids == c_ids:
                            correct_q += 1
                    elif q.question_type == 'fill_in_the_blank':
                        ans_obj = q.answers.first()
                        u_ans = u_answers.first()
                        if ans_obj and u_ans:
                            u_text = u_ans.text_response.strip().lower()
                            c_text = ans_obj.text_answer.strip().lower()
                            if u_text == c_text:
                                correct_q += 1
                
                context['correct_count'] = correct_q
                context['total_questions'] = total_q
                context['quiz_pass_mark'] = lesson.quiz.pass_mark

        return render(request, 'courses/lesson_detail_v3.html', context)


from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from .models import LessonProgress
from django.utils import timezone

@login_required
@require_POST
def toggle_lesson_complete(request, lesson_id):
    """Toggle lesson completion status for the current user"""
    lesson = get_object_or_404(Lesson, id=lesson_id)
    
    # --- LOGIC UPDATE: Prevent manual toggle for Quizzes in Restricted Mode ---
    if lesson.type == 'quiz' and lesson.module.course.is_sequential:
        return JsonResponse({
            'success': False,
            'error': 'Quiz lessons must be passed to complete.'
        }, status=403)
    
    # Get or create progress record
    progress, created = LessonProgress.objects.get_or_create(
        user=request.user,
        lesson=lesson
    )
    
    # Toggle completion
    progress.completed = not progress.completed
    if progress.completed:
        progress.completed_at = timezone.now()
    else:
        progress.completed_at = None
    progress.save()
    
    # Calculate course progress
    course = lesson.module.course
    course_progress = course.get_user_progress(request.user)
    
    return JsonResponse({
        'success': True,
        'completed': progress.completed,
        'course_progress': course_progress
    })
