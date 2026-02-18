from django.contrib import admin
from .models import Quiz, Question, Answer, QuizAttempt, UserQuestionAnswer


class AnswerInline(admin.TabularInline):
    model = Answer
    extra = 4
    fields = ('text', 'is_correct', 'text_answer')


class QuestionAdmin(admin.ModelAdmin):
    list_display = ('text', 'quiz', 'question_type', 'points', 'order')
    list_filter = ('question_type', 'quiz')
    inlines = [AnswerInline]


class QuestionInline(admin.StackedInline):
    model = Question
    extra = 1
    fields = ('text', 'description', 'question_type', 'order', 'points', 'answer_required')


class QuizAdmin(admin.ModelAdmin):
    list_display = ('title', 'pass_mark', 'time_limit', 'max_attempts', 'allow_review', 'review_limit')
    prepopulated_fields = {"slug": ("title",)}
    inlines = [QuestionInline]
    fieldsets = (
        (None, {
            'fields': ('title', 'slug', 'description')
        }),
        ('Configuración del Cuestionario', {
            'fields': (
                'pass_mark', 'time_limit', 'max_attempts', 'randomize_questions', 
                'question_layout', 'allow_review', 'review_limit'
            )
        }),
    )


class UserQuestionAnswerInline(admin.TabularInline):
    model = UserQuestionAnswer
    extra = 0
    readonly_fields = ('question', 'selected_answer', 'text_response')


class QuizAttemptAdmin(admin.ModelAdmin):
    list_display = ('user', 'quiz', 'score', 'passed', 'earned_points', 'total_points', 'review_count', 'started_at')
    list_filter = ('passed', 'quiz')
    readonly_fields = ('score', 'passed', 'total_points', 'earned_points', 'review_count')
    inlines = [UserQuestionAnswerInline]


admin.site.register(Quiz, QuizAdmin)
admin.site.register(Question, QuestionAdmin)
admin.site.register(Answer)
admin.site.register(QuizAttempt, QuizAttemptAdmin)
