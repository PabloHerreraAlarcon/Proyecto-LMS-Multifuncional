from django.db import models
from django.conf import settings
from django.utils import timezone


class Quiz(models.Model):
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True)
    slug = models.SlugField(max_length=200, unique=True)
    pass_mark = models.PositiveIntegerField(default=50, help_text="Percentage required to pass")

    # New configurable fields (Tutor LMS style)
    time_limit = models.PositiveIntegerField(
        default=0,
        help_text="Time limit in minutes. 0 = no limit."
    )
    max_attempts = models.PositiveIntegerField(
        default=0,
        help_text="Maximum attempts allowed. 0 = unlimited."
    )
    randomize_questions = models.BooleanField(
        default=False,
        help_text="Randomize question order for each attempt."
    )
    max_questions = models.PositiveIntegerField(
        default=0,
        help_text="Limit the number of questions displayed. 0 = show all."
    )

    LAYOUT_CHOICES = (
        ('one_by_one', 'One question at a time'),
        ('all_at_once', 'All questions at once'),
    )
    question_layout = models.CharField(
        max_length=20,
        choices=LAYOUT_CHOICES,
        default='one_by_one'
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name_plural = "Quizzes"

    def __str__(self):
        return self.title


class Question(models.Model):
    QUESTION_TYPES = (
        ('single', 'Single Choice'),
        ('multiple', 'Multiple Choice'),
        ('true_false', 'True / False'),
        ('fill_in_the_blank', 'Fill in the Blank'),
        ('short_answer', 'Short Answer'),
        ('open_ended', 'Open Ended'),
    )

    quiz = models.ForeignKey(Quiz, related_name='questions', on_delete=models.CASCADE)
    text = models.CharField(max_length=500)
    description = models.TextField(blank=True, help_text="Optional subtitle or hint for the question")
    question_type = models.CharField(max_length=20, choices=QUESTION_TYPES, default='single')
    order = models.PositiveIntegerField(default=0)
    points = models.PositiveIntegerField(default=1, help_text="Points/marks for this question")
    answer_required = models.BooleanField(default=True, help_text="Whether an answer is required to proceed")

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.text


class Answer(models.Model):
    question = models.ForeignKey(Question, related_name='answers', on_delete=models.CASCADE)
    text = models.CharField(max_length=200)
    is_correct = models.BooleanField(default=False)
    text_answer = models.CharField(
        max_length=500,
        blank=True,
        help_text="Correct text for fill-in-the-blank questions"
    )

    def __str__(self):
        return self.text


class QuizAttempt(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='quiz_attempts')
    quiz = models.ForeignKey(Quiz, on_delete=models.CASCADE, related_name='attempts')
    score = models.PositiveIntegerField(default=0)
    passed = models.BooleanField(default=False)
    total_points = models.PositiveIntegerField(default=0)
    earned_points = models.PositiveIntegerField(default=0)
    questions = models.ManyToManyField(Question, related_name='attempts', blank=True)
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - {self.quiz.title} - {self.score}%"

    def calculate_score(self):
        """Calculate score handling all question types with points-based grading."""
        # Use only the questions associated with this attempt if set, otherwise fallback to all
        questions = self.questions.all()
        if not questions.exists():
             questions = self.quiz.questions.all()
        
        total_points = 0
        earned_points = 0

        for question in questions:
            total_points += question.points
            user_answers = self.user_answers.filter(question=question)

            if question.question_type in ('single', 'multiple', 'true_false'):
                # Check if selected answers match correct answers
                correct_ids = set(
                    question.answers.filter(is_correct=True).values_list('id', flat=True)
                )
                selected_ids = set(
                    user_answers.values_list('selected_answer_id', flat=True)
                )
                # Remove None values
                selected_ids.discard(None)

                if correct_ids and selected_ids == correct_ids:
                    earned_points += question.points

            elif question.question_type == 'fill_in_the_blank':
                # Compare text responses with correct text_answer
                answer_obj = question.answers.first()
                if answer_obj and user_answers.exists():
                    user_text = user_answers.first().text_response.strip().lower()
                    correct_text = answer_obj.text_answer.strip().lower()
                    if user_text == correct_text:
                        earned_points += question.points

            elif question.question_type in ('short_answer', 'open_ended'):
                # These need manual grading — skip auto-scoring
                pass

        self.total_points = total_points
        self.earned_points = earned_points
        self.score = int((earned_points / total_points) * 100) if total_points > 0 else 0
        self.passed = self.score >= self.quiz.pass_mark
        self.completed_at = timezone.now()
        self.save()
        return self.score


class UserQuestionAnswer(models.Model):
    attempt = models.ForeignKey(QuizAttempt, related_name='user_answers', on_delete=models.CASCADE)
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_answer = models.ForeignKey(Answer, on_delete=models.CASCADE, null=True, blank=True)
    text_response = models.TextField(
        blank=True,
        default='',
        help_text="Text response for short_answer, open_ended, and fill_in_the_blank questions"
    )

    def __str__(self):
        return f"{self.attempt} - {self.question}"
