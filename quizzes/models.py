from django.db import models
from django.conf import settings
from django.utils import timezone


class Quiz(models.Model):
    title = models.CharField("Título", max_length=200)
    description = models.TextField("Descripción", blank=True)
    slug = models.SlugField("Slug", max_length=200, unique=True)
    pass_mark = models.PositiveIntegerField("Nota de aprobación", default=50, help_text="Porcentaje requerido para aprobar")

    # New configurable fields (Tutor LMS style)
    time_limit = models.PositiveIntegerField(
        "Límite de tiempo",
        default=0,
        help_text="Límite de tiempo en minutos. 0 = sin límite."
    )
    max_attempts = models.PositiveIntegerField(
        "Intentos máximos",
        default=0,
        help_text="Intentos máximos permitidos. 0 = ilimitados."
    )
    randomize_questions = models.BooleanField(
        "Aleatorizar preguntas",
        default=False,
        help_text="Aleatorizar el orden de las preguntas en cada intento."
    )
    max_questions = models.PositiveIntegerField(
        "Límite de preguntas",
        default=0,
        help_text="Limitar el número de preguntas mostradas. 0 = mostrar todas."
    )
    allow_review = models.BooleanField(
        "Permitir revisión",
        default=True,
        help_text="Permitir que el alumno revise sus respuestas después de completar el cuestionario."
    )
    review_limit = models.PositiveIntegerField(
        "Límite de revisiones",
        default=0,
        help_text="Número máximo de veces que el alumno puede revisar este intento. 0 = ilimitado."
    )

    LAYOUT_CHOICES = (
        ('one_by_one', 'Una pregunta a la vez'),
        ('all_at_once', 'Todas las preguntas a la vez'),
    )
    question_layout = models.CharField(
        "Diseño de preguntas",
        max_length=20,
        choices=LAYOUT_CHOICES,
        default='one_by_one'
    )

    created_at = models.DateTimeField("Creado el", auto_now_add=True)
    updated_at = models.DateTimeField("Actualizado el", auto_now=True)

    class Meta:
        verbose_name = "Cuestionario"
        verbose_name_plural = "Cuestionarios"

    def __str__(self):
        return self.title


class Question(models.Model):
    QUESTION_TYPES = (
        ('single', 'Opción Única'),
        ('multiple', 'Opción Múltiple'),
        ('true_false', 'Verdadero / Falso'),
        ('fill_in_the_blank', 'Completar Espacio'),
        ('short_answer', 'Respuesta Corta'),
        ('open_ended', 'Pregunta Abierta'),
    )

    quiz = models.ForeignKey(
        Quiz, 
        related_name='questions', 
        on_delete=models.CASCADE,
        verbose_name="Cuestionario"
    )
    text = models.CharField("Texto de la pregunta", max_length=500)
    description = models.TextField("Descripción", blank=True, help_text="Subtítulo opcional o pista para la pregunta")
    question_type = models.CharField("Tipo de pregunta", max_length=20, choices=QUESTION_TYPES, default='single')
    order = models.PositiveIntegerField("Orden", default=0)
    points = models.PositiveIntegerField("Puntos", default=1, help_text="Puntos/nota para esta pregunta")
    answer_required = models.BooleanField("Respuesta obligatoria", default=True, help_text="Si se requiere una respuesta para continuar")

    class Meta:
        ordering = ['order']
        verbose_name = "Pregunta"
        verbose_name_plural = "Preguntas"

    def __str__(self):
        return self.text


class Answer(models.Model):
    question = models.ForeignKey(
        Question, 
        related_name='answers', 
        on_delete=models.CASCADE,
        verbose_name="Pregunta"
    )
    text = models.CharField("Texto de la respuesta", max_length=200)
    is_correct = models.BooleanField("Es correcta", default=False)
    text_answer = models.CharField(
        "Respuesta de texto",
        max_length=500,
        blank=True,
        help_text="Texto correcto para preguntas de completar espacios"
    )

    class Meta:
        verbose_name = "Respuesta"
        verbose_name_plural = "Respuestas"

    def __str__(self):
        return self.text


class QuizAttempt(models.Model):
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='quiz_attempts',
        verbose_name="Usuario"
    )
    quiz = models.ForeignKey(
        Quiz, 
        on_delete=models.CASCADE, 
        related_name='attempts',
        verbose_name="Cuestionario"
    )
    score = models.PositiveIntegerField("Puntaje", default=0)
    passed = models.BooleanField("Aprobado", default=False)
    total_points = models.PositiveIntegerField("Puntos totales", default=0)
    earned_points = models.PositiveIntegerField("Puntos obtenidos", default=0)
    questions = models.ManyToManyField(
        Question, 
        related_name='attempts', 
        blank=True,
        verbose_name="Preguntas"
    )
    started_at = models.DateTimeField("Iniciado el", auto_now_add=True)
    completed_at = models.DateTimeField("Completado el", null=True, blank=True)
    timestamp = models.DateTimeField("Fecha/Hora", auto_now_add=True)
    review_count = models.PositiveIntegerField("Contador de revisiones", default=0)

    class Meta:
        verbose_name = "Intento de cuestionario"
        verbose_name_plural = "Intentos de cuestionario"

    def __str__(self):
        return f"{self.user.username} - {self.quiz.title} - {self.score}%"

    def can_review(self, user=None):
        """Calcula si el intento puede ser revisado según las reglas del cuestionario."""
        if not self.quiz.allow_review:
            return False
        
        # If a user is provided, check if they are staff viewing someone else's attempt
        if user and (user.is_staff or user.is_superuser) and self.user != user:
            return True

        # Handle cases where review_count might be None
        current_reviews = self.review_count or 0
        if self.quiz.review_limit > 0 and current_reviews >= self.quiz.review_limit:
            return False
        return True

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
    attempt = models.ForeignKey(
        QuizAttempt, 
        related_name='user_answers', 
        on_delete=models.CASCADE,
        verbose_name="Intento"
    )
    question = models.ForeignKey(
        Question, 
        on_delete=models.CASCADE,
        verbose_name="Pregunta"
    )
    selected_answer = models.ForeignKey(
        Answer, 
        on_delete=models.CASCADE, 
        null=True, 
        blank=True,
        verbose_name="Respuesta seleccionada"
    )
    text_response = models.TextField(
        "Respuesta de texto",
        blank=True,
        default='',
        help_text="Respuesta de texto para preguntas cortas, abiertas y completar espacios"
    )

    class Meta:
        verbose_name = "Respuesta de usuario"
        verbose_name_plural = "Respuestas de usuario"

    def __str__(self):
        return f"{self.attempt} - {self.question}"

