from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.generic import DetailView
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib import messages
from django.utils import timezone
from .models import Quiz, QuizAttempt, Question, Answer, UserQuestionAnswer
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from django.views.decorators.cache import never_cache
import json
import random
from courses.services import get_annotated_course_structure

class QuizDetailView(LoginRequiredMixin, DetailView):
    model = Quiz
    template_name = 'quizzes/quiz_detail.html'
    context_object_name = 'quiz'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['previous_attempts'] = QuizAttempt.objects.filter(
            user=self.request.user, 
            quiz=self.object
        ).order_by('-timestamp')
        return context

@login_required
@never_cache
def quiz_take(request, slug):
    quiz = get_object_or_404(Quiz, slug=slug)
    
    # Validation: Only allow access if 'start=true' O questions already in session (for refresh)
    has_questions_in_session = f'quiz_{quiz.id}_questions' in request.session
    is_starting = request.GET.get('start') == 'true'
    
    if request.method == 'GET' and not is_starting and not has_questions_in_session:
        # If trying to access without starting or session data, redirect back
        from courses.models import Lesson
        lesson = Lesson.objects.filter(quiz=quiz).first()
        if lesson:
            return redirect('courses:lesson_detail', course_slug=lesson.module.course.slug, lesson_id=lesson.id)
        return redirect('quizzes:quiz_detail', slug=quiz.slug)

    # Check max attempts
    # Staff only bypasses if supervisor mode is manually activated
    supervisor_active = request.user.is_staff and request.GET.get('supervisor_active') == 'true'
    
    if quiz.max_attempts > 0 and not supervisor_active:
        attempts_count = QuizAttempt.objects.filter(user=request.user, quiz=quiz).count()
        if attempts_count >= quiz.max_attempts:
            messages.error(request, f"Has alcanzado el límite máximo de {quiz.max_attempts} intentos para este cuestionario.")
            return redirect('quizzes:quiz_detail', slug=quiz.slug)

    if request.method == 'POST':
        # Create attempt
        attempt = QuizAttempt.objects.create(
            user=request.user,
            quiz=quiz
        )
        
        # Process answers
        q_ids = request.session.get(f'quiz_{quiz.id}_questions', [])
        for qid in q_ids:
            try:
                question = Question.objects.get(id=qid)
            except Question.DoesNotExist:
                continue
            
            if question.question_type in ('single', 'multiple', 'true_false'):
                answer_ids = request.POST.getlist(f'question_{qid}')
                for aid in answer_ids:
                    if aid:
                        try:
                            answer = Answer.objects.get(id=int(aid))
                            UserQuestionAnswer.objects.create(
                                attempt=attempt,
                                question=question,
                                selected_answer=answer
                            )
                        except (Answer.DoesNotExist, ValueError):
                            continue
            else:
                text_resp = request.POST.get(f'question_{qid}', '')
                UserQuestionAnswer.objects.create(
                    attempt=attempt,
                    question=question,
                    text_response=text_resp
                )
        
        # Calculate score
        score = attempt.calculate_score()
        
        # --- LOGIC UPDATE: Auto-complete lesson if passed ---
        from courses.models import Lesson
        lesson = Lesson.objects.filter(quiz=quiz).first()
        if attempt.passed and lesson:
            from courses.models import LessonProgress
            LessonProgress.objects.update_or_create(
                user=request.user,
                lesson=lesson,
                defaults={
                    'completed': True,
                    'completed_at': timezone.now()
                }
            )
            
        # Redirect to results page
        # Clear session questions once submitted to prevent re-entry via back button
        if f'quiz_{quiz.id}_questions' in request.session:
            del request.session[f'quiz_{quiz.id}_questions']

        return redirect('quizzes:quiz_result', slug=quiz.slug, attempt_id=attempt.id)

    # GET request: Prepare questions
    all_questions = list(quiz.questions.all().order_by('order'))
    if quiz.randomize_questions:
        random.shuffle(all_questions)
    
    questions_to_serve = all_questions
    if quiz.max_questions > 0 and len(all_questions) > quiz.max_questions:
        questions_to_serve = all_questions[:quiz.max_questions]
        
    # Store served questions in session for validation
    request.session[f'quiz_{quiz.id}_questions'] = [q.id for q in questions_to_serve]
    
    # Prepare data for JS
    questions_data = []
    for q in questions_to_serve:
        answers_list = []
        for a in q.answers.all():
            answers_list.append({
                'id': a.id,
                'text': a.text,
            })
        
        questions_data.append({
            'id': q.id,
            'text': q.text,
            'description': q.description,
            'question_type': q.question_type,
            'points': q.points,
            'answer_required': q.answer_required,
            'answers': answers_list,
        })

    from courses.models import Lesson
    lesson = Lesson.objects.filter(quiz=quiz).first()
    course = lesson.module.course if lesson else None
    
    # --- Sidebar & Progress Context ---
    modules = []
    user_progress = 0
    if course:
        modules = get_annotated_course_structure(course, request.user)
        user_progress = course.get_user_progress(request.user)

    context = {
        'quiz': quiz,
        'course': course,
        'current_lesson': lesson,  # Use 'current_lesson' to match sidebar.html expectation
        'modules': modules,
        'user_progress': user_progress,
        'questions_json': json.dumps(questions_data),
        'total_questions': len(questions_to_serve),
        'attempt_count': QuizAttempt.objects.filter(user=request.user, quiz=quiz).count(),
    }
    return render(request, 'quizzes/quiz_take.html', context)

@login_required
def quiz_result(request, slug, attempt_id):
    is_ajax = request.headers.get('x-requested-with') == 'XMLHttpRequest' or request.GET.get('ajax') == '1'
    from courses.services import get_annotated_course_structure
    
    try:
        quiz = get_object_or_404(Quiz, slug=slug)
        attempt = get_object_or_404(QuizAttempt, id=attempt_id, quiz=quiz)
        
        # Check permissions
        is_staff = request.user.is_staff or request.user.is_superuser
        is_owner = (attempt.user == request.user)
        
        # Admin bypasses restrictions ONLY if supervisor mode is active OR if they are staff and we want to allow it
        # Prefer the parameter for explicit toggle, but ensure it works for superusers/staff
        param_active = request.GET.get('supervisor_active') == 'true'
        supervisor_active = is_staff and param_active
        
        # Determine if a regular student would be blocked
        student_review_blocked = False
        block_reason = ""
        
        if not quiz.allow_review:
            student_review_blocked = True
            block_reason = "La revisión detallada está desactivada para este cuestionario."
        else:
            current_reviews = attempt.review_count or 0
            if quiz.review_limit > 0 and current_reviews >= quiz.review_limit:
                student_review_blocked = True
                block_reason = f"Has alcanzado el límite de revisiones permitidas ({quiz.review_limit}) para este intento."
        
        # Actual access block depends on supervisor mode
        review_blocked = student_review_blocked and not supervisor_active
        
        if not review_blocked and is_owner:
            # Only increment count if the owner is viewing (student mode)
            attempt.review_count = (attempt.review_count or 0) + 1
            attempt.save(update_fields=['review_count'])

        results = []
        can_bypass = is_staff and not is_owner
        
        if not review_blocked or can_bypass or supervisor_active:
            all_questions = quiz.questions.all().order_by('order')
            for question in all_questions:
                user_answers = attempt.user_answers.filter(question=question)
                
                q_result = {
                    'question': question,
                    'user_answers': user_answers,
                    'is_correct': False,
                    'points_earned': 0,
                    'user_text': [],
                    'correct_answers': [],
                    'correct_text': '',
                }
                
                if question.question_type in ('single', 'multiple', 'true_false'):
                    correct_ans_queryset = question.answers.filter(is_correct=True)
                    correct_ids = set(correct_ans_queryset.values_list('id', flat=True))
                    selected_ids = set(user_answers.values_list('selected_answer_id', flat=True))
                    selected_ids.discard(None)
                    
                    q_result['is_correct'] = (correct_ids == selected_ids) if correct_ids else False
                    q_result['points_earned'] = question.points if q_result['is_correct'] else 0
                    q_result['correct_answers'] = correct_ans_queryset
                    
                    u_texts = []
                    for ua in user_answers:
                        if ua.selected_answer:
                            u_texts.append(ua.selected_answer.text)
                    q_result['user_text'] = u_texts
                
                elif question.question_type == 'fill_in_the_blank':
                    answer_obj = question.answers.first()
                    user_ans = user_answers.first()
                    u_raw = user_ans.text_response if user_ans and user_ans.text_response else ''
                    c_raw = answer_obj.text_answer if answer_obj and answer_obj.text_answer else ''
                    
                    q_result['is_correct'] = (u_raw.strip().lower() == c_raw.strip().lower()) if c_raw else False
                    q_result['points_earned'] = question.points if q_result['is_correct'] else 0
                    q_result['user_text'] = u_raw
                    q_result['correct_text'] = c_raw
                
                elif question.question_type in ('short_answer', 'open_ended'):
                    user_ans = user_answers.first()
                    q_result['user_text'] = user_ans.text_response if user_ans and user_ans.text_response else ''
                    q_result['needs_manual_grading'] = True
                
                results.append(q_result)
        
        from courses.models import Lesson
        lesson = Lesson.objects.filter(quiz=quiz).first()
        course = lesson.module.course if lesson else None
        
        # --- Sidebar & Progress Context ---
        modules = []
        user_progress = 0
        if course:
            modules = get_annotated_course_structure(course, request.user)
            user_progress = course.get_user_progress(request.user)
        
        # Determine if they can retry
        can_retry = True
        if quiz.max_attempts > 0:
            attempts_count = QuizAttempt.objects.filter(user=request.user, quiz=quiz).count()
            if attempts_count >= quiz.max_attempts:
                can_retry = False
        
        context = {
            'quiz': quiz,
            'attempt': attempt,
            'results': results,
            'correct_count': sum(1 for r in results if r.get('is_correct')),
            'total_questions': len(results),
            'review_blocked': review_blocked,
            'student_review_blocked': student_review_blocked,
            'block_reason': block_reason,
            'course': course,
            'current_lesson': lesson,
            'modules': modules,
            'user_progress': user_progress,
            'can_retry': can_retry,
            'is_supervisor_mode': supervisor_active,
        }

        if is_ajax:
            return render(request, 'quizzes/partials/quiz_result_modal_content.html', context)
        return render(request, 'quizzes/quiz_result.html', context)

    except Exception as e:
        import traceback
        error_msg = f"Error en quiz_result: {str(e)}\n{traceback.format_exc()}"
        print(error_msg)
        if is_ajax:
            return JsonResponse({'error': str(e), 'details': error_msg}, status=500)
        raise

@login_required
@require_POST
def manual_grade_quiz(request, attempt_id):
    if not request.user.is_staff:
        return JsonResponse({'success': False, 'error': 'No autorizado'}, status=403)
        
    attempt = get_object_or_404(QuizAttempt, id=attempt_id)
    # Manual grading logic
    return JsonResponse({'success': True})
