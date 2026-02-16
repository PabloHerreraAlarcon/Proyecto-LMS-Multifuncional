from django.urls import path
from . import views, api

app_name = 'courses'

urlpatterns = [
    path('', views.CourseListView.as_view(), name='list'),
    path('<slug:slug>/', views.CourseDetailView.as_view(), name='detail'),
    path('<slug:course_slug>/<int:lesson_id>/', views.LessonDetailView.as_view(), name='lesson_detail'),
    path('lesson/<int:lesson_id>/toggle-complete/', views.toggle_lesson_complete, name='toggle_lesson_complete'),

    # Course Builder
    path('<slug:course_slug>/builder/', views.CourseBuilderView.as_view(), name='course_builder'),

    # API Endpoints
    path('api/<slug:course_slug>/structure/', api.CourseBuilderDataView.as_view(), name='api_course_structure'),
    path('api/<slug:course_slug>/settings/', api.CourseSettingsUpdateView.as_view(), name='api_course_settings'),
    path('api/<slug:course_slug>/module/create/', api.ModuleCreateView.as_view(), name='api_module_create'),
    path('api/module/<int:module_id>/update/', api.ModuleUpdateView.as_view(), name='api_module_update'),
    path('api/module/<int:module_id>/delete/', api.ModuleDeleteView.as_view(), name='api_module_delete'),
    
    path('api/module/<int:module_id>/lesson/create/', api.LessonCreateView.as_view(), name='api_lesson_create'),
    path('api/lesson/<int:lesson_id>/update/', api.LessonUpdateView.as_view(), name='api_lesson_update'),
    path('api/lesson/<int:lesson_id>/delete/', api.LessonDeleteView.as_view(), name='api_lesson_delete'),
    
    path('api/reorder/', api.ReorderView.as_view(), name='api_reorder'),
    path('api/chat/', api.CourseChatView.as_view(), name='api_course_chat'),
]
