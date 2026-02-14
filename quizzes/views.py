import json
import random

from django.shortcuts import render, get_object_or_404, redirect
from django.views.generic import DetailView
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.contrib import messages
from django.http import JsonResponse
from django.utils import timezone

from .models import Quiz, QuizAttempt, Question, Answer, UserQuestionAnswer


@method_decorator(login_required, name='dispatch')
class QuizDetailView(DetailView):
    model = Quiz
    template_name = 'quizzes/quiz_detail.html'
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['previous_attempts'] = QuizAttempt.objects.filter(
            user=self.request.user, 
            quiz=self.object
        ).order_by('-timestamp')
        return context


@login_required
def quiz_take(request, slug):
    from courses.models import Lesson
    
    quiz = get_object_or_404(Quiz, slug=slug)
    
    # Find the lesson associated with this quiz to get course context
    lesson = Lesson.objects.filter(quiz=quiz).first()
    course = lesson.module.course if lesson else None
    
    # Check max attempts
    attempt_count = QuizAttempt.objects.filter(user=request.user, quiz=quiz).count()
    if quiz.max_attempts > 0 and attempt_count >= quiz.max_attempts:
        messages.error(request, "Has alcanzado el número máximo de intentos para este cuestionario.")
        if lesson:
            return redirect(lesson.get_absolute_url())
        return redirect('quizzes:quiz_detail', slug=quiz.slug)
    
    if request.method == 'POST':
        # Retrieve the questions served for this session
        q_ids = request.session.get(f'quiz_{quiz.id}_questions')
        attempt_questions = []
        
        if q_ids:
             # Preserve order from session
             attempt_questions = [get_object_or_404(Question, id=qid) for qid in q_ids]
        else:
             # Fallback if session expired or direct POST
             attempt_questions = list(quiz.questions.all())

        # Process submitted answers from JSON
        attempt = QuizAttempt.objects.create(user=request.user, quiz=quiz)
        
        # Associate questions with attempt (snapshot)
        attempt.questions.set(attempt_questions)
        
        # Parse answers from form POST data
        for question in attempt_questions:
            field_name = f"question_{question.id}"
            
            if question.question_type in ('single', 'true_false'):
                answer_id = request.POST.get(field_name)
                if answer_id:
                    try:
                        answer = Answer.objects.get(id=int(answer_id))
                        UserQuestionAnswer.objects.create(
                            attempt=attempt,
                            question=question,
                            selected_answer=answer
                        )
                    except (Answer.DoesNotExist, ValueError):
                        pass
            
            elif question.question_type == 'multiple':
                answer_ids = request.POST.getlist(field_name)
                for ans_id in answer_ids:
                    try:
                        answer = Answer.objects.get(id=int(ans_id))
                        UserQuestionAnswer.objects.create(
                            attempt=attempt,
                            question=question,
                            selected_answer=answer
                        )
                    except (Answer.DoesNotExist, ValueError):
                        pass
            
            elif question.question_type in ('fill_in_the_blank', 'short_answer', 'open_ended'):
                text_response = request.POST.get(field_name, '').strip()
                if text_response:
                    UserQuestionAnswer.objects.create(
                        attempt=attempt,
                        question=question,
                        text_response=text_response
                    )
        
        # Calculate Score
        score = attempt.calculate_score()
        
        # --- LOGIC UPDATE: Auto-complete lesson if passed ---
        if attempt.passed and lesson:
            from courses.models import LessonProgress
            # Ensure the lesson is marked as completed
            LessonProgress.objects.update_or_create(
                user=request.user,
                lesson=lesson,
                defaults={
                    'completed': True,
                    'completed_at': timezone.now()
                }
            )

        if attempt.passed:
            messages.success(request, f"¡Cuestionario completado! Puntuación: {score}%")
        else:
            messages.warning(request, f"Cuestionario completado. Puntuación: {score}%")
        
        # Redirect to lesson detail with attempt parameter
        if lesson:
            return redirect(f"{lesson.get_absolute_url()}?attempt={attempt.id}")
        else:
            return redirect('quizzes:quiz_result', slug=quiz.slug, attempt_id=attempt.id)
    
    # GET: Build questions data as JSON for JavaScript quiz engine
    all_questions = list(quiz.questions.all().order_by('order'))
    
    if quiz.randomize_questions:
        random.shuffle(all_questions)
    
    # Apply Max Questions limit
    questions_to_serve = all_questions
    if quiz.max_questions > 0 and len(all_questions) > quiz.max_questions:
        questions_to_serve = all_questions[:quiz.max_questions]
        
    # Store IDs in session for POST validation
    request.session[f'quiz_{quiz.id}_questions'] = [q.id for q in questions_to_serve]
    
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
    
    # Annotate all lessons with completion status for sidebar
    modules = []
    if course:
        modules = course.modules.all().prefetch_related('lessons')
        for module in modules:
            for l in module.lessons.all():
                l.is_completed_status = l.is_completed_by(request.user)
        if lesson:
            lesson.is_completed_status = lesson.is_completed_by(request.user)
    
    context = {
        'quiz': quiz,
        'course': course,
        'modules': modules,
        'current_lesson': lesson,
        'user_progress': course.get_user_progress(request.user) if course else 0,
        'questions_json': json.dumps(questions_data, ensure_ascii=False),
        'attempt_count': attempt_count,
    }
    return render(request, 'quizzes/quiz_take.html', context)


@login_required
def quiz_result(request, slug, attempt_id):
    quiz = get_object_or_404(Quiz, slug=slug)
    attempt = get_object_or_404(QuizAttempt, id=attempt_id, user=request.user, quiz=quiz)
    
    # Build detailed results per question
    results = []
    for question in quiz.questions.all().order_by('order'):
        user_answers = attempt.user_answers.filter(question=question)
        
        q_result = {
            'question': question,
            'user_answers': user_answers,
            'is_correct': False,
            'points_earned': 0,
        }
        
        if question.question_type in ('single', 'multiple', 'true_false'):
            correct_ids = set(
                question.answers.filter(is_correct=True).values_list('id', flat=True)
            )
            selected_ids = set(
                user_answers.values_list('selected_answer_id', flat=True)
            )
            selected_ids.discard(None)
            q_result['is_correct'] = (correct_ids == selected_ids) if correct_ids else False
            q_result['points_earned'] = question.points if q_result['is_correct'] else 0
            q_result['correct_answers'] = question.answers.filter(is_correct=True)
            q_result['selected_answers'] = [ua.selected_answer for ua in user_answers if ua.selected_answer]
        
        elif question.question_type == 'fill_in_the_blank':
            answer_obj = question.answers.first()
            user_text = user_answers.first().text_response.strip().lower() if user_answers.exists() else ''
            correct_text = answer_obj.text_answer.strip().lower() if answer_obj else ''
            q_result['is_correct'] = (user_text == correct_text) if correct_text else False
            q_result['points_earned'] = question.points if q_result['is_correct'] else 0
            q_result['user_text'] = user_answers.first().text_response if user_answers.exists() else ''
            q_result['correct_text'] = answer_obj.text_answer if answer_obj else ''
        
        elif question.question_type in ('short_answer', 'open_ended'):
            q_result['user_text'] = user_answers.first().text_response if user_answers.exists() else ''
            q_result['needs_manual_grading'] = True
        
        results.append(q_result)
    
    # Find lesson for navigation
    from courses.models import Lesson
    lesson = Lesson.objects.filter(quiz=quiz).first()
    course = lesson.module.course if lesson else None
    
    return render(request, 'quizzes/quiz_result.html', {
        'quiz': quiz,
        'attempt': attempt,
        'results': results,
        'course': course,
        'current_lesson': lesson,
    })
