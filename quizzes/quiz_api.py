"""
Quiz API endpoints for the Course Builder's inline quiz editor.
Provides CRUD operations for quizzes, questions, and answers.
"""
import json
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404
from django.utils.text import slugify
from django.db.models import Max
from .models import Quiz, Question, Answer


def _parse_body(request):
    """Parse JSON body from request."""
    try:
        return json.loads(request.body)
    except (json.JSONDecodeError, ValueError):
        return {}


def _quiz_to_dict(quiz):
    """Serialize a Quiz with all questions and answers."""
    questions = []
    for q in quiz.questions.all().order_by('order'):
        answers = []
        for a in q.answers.all():
            answers.append({
                'id': a.id,
                'text': a.text,
                'is_correct': a.is_correct,
                'text_answer': a.text_answer,
            })
        questions.append({
            'id': q.id,
            'text': q.text,
            'description': q.description,
            'question_type': q.question_type,
            'order': q.order,
            'points': q.points,
            'answer_required': q.answer_required,
            'answers': answers,
        })

    return {
        'id': quiz.id,
        'title': quiz.title,
        'slug': quiz.slug,
        'description': quiz.description,
        'pass_mark': quiz.pass_mark,
        'time_limit': quiz.time_limit,
        'max_attempts': quiz.max_attempts,
        'randomize_questions': quiz.randomize_questions,
        'max_questions': quiz.max_questions,
        'question_layout': quiz.question_layout,
        'allow_review': quiz.allow_review,
        'review_limit': quiz.review_limit,
        'show_final_grade': quiz.show_final_grade,
        'show_percentage': quiz.show_percentage,
        'questions': questions,
    }


@login_required
def quiz_detail_api(request, quiz_id):
    """GET: Return quiz with all questions and answers."""
    quiz = get_object_or_404(Quiz, id=quiz_id)
    return JsonResponse(_quiz_to_dict(quiz))


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def quiz_create_api(request):
    """Create a new quiz. Returns the new quiz data."""
    data = _parse_body(request)
    title = data.get('title', 'New Quiz')

    # Generate unique slug
    base_slug = slugify(title) or 'quiz'
    slug = base_slug
    counter = 1
    while Quiz.objects.filter(slug=slug).exists():
        slug = f"{base_slug}-{counter}"
        counter += 1

    quiz = Quiz.objects.create(
        title=title,
        slug=slug,
        description=data.get('description', ''),
        pass_mark=data.get('pass_mark', 50),
        time_limit=data.get('time_limit', 0),
        max_attempts=data.get('max_attempts', 0),
        randomize_questions=data.get('randomize_questions', False),
        max_questions=data.get('max_questions', 0),
        question_layout=data.get('question_layout', 'one_by_one'),
        allow_review=data.get('allow_review', True),
        review_limit=data.get('review_limit', 0),
        show_final_grade=data.get('show_final_grade', True),
        show_percentage=data.get('show_percentage', True),
    )
    return JsonResponse(_quiz_to_dict(quiz))


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def quiz_update_api(request, quiz_id):
    """Update quiz settings."""
    quiz = get_object_or_404(Quiz, id=quiz_id)
    data = _parse_body(request)

    for field in ('title', 'description', 'pass_mark', 'time_limit',
                  'max_attempts', 'randomize_questions', 'max_questions', 
                  'question_layout', 'allow_review', 'review_limit',
                  'show_final_grade', 'show_percentage'):
        if field in data:
            setattr(quiz, field, data[field])

    # Update slug if title changed
    if 'title' in data:
        base_slug = slugify(data['title']) or 'quiz'
        slug = base_slug
        counter = 1
        while Quiz.objects.filter(slug=slug).exclude(id=quiz.id).exists():
            slug = f"{base_slug}-{counter}"
            counter += 1
        quiz.slug = slug

    quiz.save()
    return JsonResponse(_quiz_to_dict(quiz))


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def question_create_api(request, quiz_id):
    """Add a question to a quiz."""
    quiz = get_object_or_404(Quiz, id=quiz_id)
    data = _parse_body(request)

    # Determine next order
    max_order = quiz.questions.aggregate(Max('order'))['order__max'] or 0

    question = Question.objects.create(
        quiz=quiz,
        text=data.get('text', 'New Question'),
        description=data.get('description', ''),
        question_type=data.get('question_type', 'single'),
        order=max_order + 1,
        points=data.get('points', 1),
        answer_required=data.get('answer_required', True),
    )

    # Create answers if provided
    answers_data = data.get('answers', [])
    for ans in answers_data:
        Answer.objects.create(
            question=question,
            text=ans.get('text', ''),
            is_correct=ans.get('is_correct', False),
            text_answer=ans.get('text_answer', ''),
        )

    # For true_false, auto-create True/False answers if none provided
    if question.question_type == 'true_false' and not answers_data:
        Answer.objects.create(question=question, text='Verdadero', is_correct=True)
        Answer.objects.create(question=question, text='Falso', is_correct=False)

    return JsonResponse(_quiz_to_dict(quiz))





@csrf_exempt
@login_required
@require_http_methods(["POST"])
def question_update_api(request, quiz_id, question_id):
    """Update a question and its answers."""
    quiz = get_object_or_404(Quiz, id=quiz_id)
    question = get_object_or_404(Question, id=question_id, quiz=quiz)
    data = _parse_body(request)

    for field in ('text', 'description', 'question_type', 'points', 'answer_required'):
        if field in data:
            setattr(question, field, data[field])
    question.save()

    # Update answers if provided
    if 'answers' in data:
        # Delete existing answers and recreate
        question.answers.all().delete()
        for ans in data['answers']:
            Answer.objects.create(
                question=question,
                text=ans.get('text', ''),
                is_correct=ans.get('is_correct', False),
                text_answer=ans.get('text_answer', ''),
            )

    return JsonResponse(_quiz_to_dict(quiz))


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def question_delete_api(request, quiz_id, question_id):
    """Delete a question."""
    quiz = get_object_or_404(Quiz, id=quiz_id)
    question = get_object_or_404(Question, id=question_id, quiz=quiz)
    question.delete()
    return JsonResponse(_quiz_to_dict(quiz))


@csrf_exempt
@login_required
@require_http_methods(["POST"])
def question_reorder_api(request, quiz_id):
    """Reorder questions. Expects { "order": [id1, id2, id3, ...] }"""
    quiz = get_object_or_404(Quiz, id=quiz_id)
    data = _parse_body(request)
    order_list = data.get('order', [])

    for index, q_id in enumerate(order_list):
        Question.objects.filter(id=q_id, quiz=quiz).update(order=index)

    return JsonResponse(_quiz_to_dict(quiz))
