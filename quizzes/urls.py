from django.urls import path
from . import views
from . import quiz_api

app_name = 'quizzes'

urlpatterns = [
    path('<slug:slug>/', views.QuizDetailView.as_view(), name='quiz_detail'),
    path('<slug:slug>/take/', views.quiz_take, name='quiz_take'),
    path('<slug:slug>/result/<int:attempt_id>/', views.quiz_result, name='quiz_result'),

    # Quiz API endpoints (for course builder)
    path('api/create/', quiz_api.quiz_create_api, name='api_quiz_create'),
    path('api/<int:quiz_id>/', quiz_api.quiz_detail_api, name='api_quiz_detail'),
    path('api/<int:quiz_id>/update/', quiz_api.quiz_update_api, name='api_quiz_update'),
    path('api/<int:quiz_id>/question/create/', quiz_api.question_create_api, name='api_question_create'),
    path('api/<int:quiz_id>/question/<int:question_id>/update/', quiz_api.question_update_api, name='api_question_update'),
    path('api/<int:quiz_id>/question/<int:question_id>/delete/', quiz_api.question_delete_api, name='api_question_delete'),
    path('api/<int:quiz_id>/question/reorder/', quiz_api.question_reorder_api, name='api_question_reorder'),
]
