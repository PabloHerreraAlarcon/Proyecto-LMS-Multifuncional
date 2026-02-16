import json
from django.http import JsonResponse
from django.views import View
from django.shortcuts import get_object_or_404
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.mixins import UserPassesTestMixin, LoginRequiredMixin
from django.utils.text import slugify
from .models import Course, Module, Lesson
from quizzes.models import Quiz
from datetime import datetime

class StaffRequiredMixin(LoginRequiredMixin, UserPassesTestMixin):
    def test_func(self):
        return self.request.user.is_staff or self.request.user.is_superuser

class CourseBuilderDataView(StaffRequiredMixin, View):
    def get(self, request, course_slug):
        course = get_object_or_404(Course, slug=course_slug)
        modules = []
        for module in course.modules.all().order_by('order'):
            lessons = []
            for lesson in module.lessons.all().order_by('order'):
                # Check locked status logic (just for reference if needed, but builder sees all)
                lessons.append({
                    'id': lesson.id,
                    'title': lesson.title,
                    'type': lesson.type,
                    'order': lesson.order,
                    'video_url': lesson.video_url,
                    'content': lesson.content,
                    'release_date': lesson.release_date.strftime('%Y-%m-%dT%H:%M') if lesson.release_date else None,
                    'days_after_enrollment': lesson.days_after_enrollment,
                    'quiz_id': lesson.quiz_id,
                    'transcript': lesson.transcript,
                })
            modules.append({
                'id': module.id,
                'title': module.title,
                'order': module.order,
                'lessons': lessons
            })
        
        return JsonResponse({
            'course': {
                'id': course.id,
                'title': course.title,
                'slug': course.slug,
                'is_sequential': course.is_sequential,
                'min_video_percentage': course.min_video_percentage,
                'is_video_strict': course.is_video_strict,
                'color_nav_bg': course.color_nav_bg,
                'color_text': course.color_text,
                'color_accent': course.color_accent,
                'color_border': course.color_border,
                'color_hover': course.color_hover
            },
            'modules': modules
        })

@method_decorator(csrf_exempt, name='dispatch')
class ModuleCreateView(StaffRequiredMixin, View):
    def post(self, request, course_slug):
        course = get_object_or_404(Course, slug=course_slug)
        data = json.loads(request.body)
        title = data.get('title')
        if not title:
            return JsonResponse({'error': 'Title is required'}, status=400)
        
        # Determine order: last + 1
        last_module = course.modules.order_by('-order').first()
        order = last_module.order + 1 if last_module else 0
        
        module = Module.objects.create(course=course, title=title, order=order)
        return JsonResponse({'id': module.id, 'title': module.title, 'order': module.order, 'lessons': []})

@method_decorator(csrf_exempt, name='dispatch')
class ModuleUpdateView(StaffRequiredMixin, View):
    def post(self, request, module_id):
        module = get_object_or_404(Module, id=module_id)
        data = json.loads(request.body)
        if 'title' in data:
            module.title = data['title']
            module.save()
        return JsonResponse({'status': 'success'})

@method_decorator(csrf_exempt, name='dispatch')
class ModuleDeleteView(StaffRequiredMixin, View):
    def post(self, request, module_id):
        module = get_object_or_404(Module, id=module_id)
        module.delete()
        return JsonResponse({'status': 'success'})

@method_decorator(csrf_exempt, name='dispatch')
class LessonCreateView(StaffRequiredMixin, View):
    def post(self, request, module_id):
        module = get_object_or_404(Module, id=module_id)
        data = json.loads(request.body)
        title = data.get('title')
        if not title:
            return JsonResponse({'error': 'Title is required'}, status=400)
        
        # Determine order
        last_lesson = module.lessons.order_by('-order').first()
        order = last_lesson.order + 1 if last_lesson else 0
        
        lesson = Lesson.objects.create(
            module=module, 
            title=title, 
            order=order,
            type=data.get('type', 'article'),
            video_url=data.get('video_url', ''),
            content=data.get('content', ''),
            transcript=data.get('transcript', ''),
            days_after_enrollment=data.get('days_after_enrollment', None)
        )
        # Handle release_date
        rd = data.get('release_date')
        if rd:
            try:
                lesson.release_date = datetime.fromisoformat(rd)
                lesson.save()
            except ValueError:
                pass

        # Auto-create Quiz when lesson type is 'quiz'
        if lesson.type == 'quiz' and not lesson.quiz:
            base_slug = slugify(title) or 'quiz'
            slug = base_slug
            counter = 1
            while Quiz.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            quiz_obj = Quiz.objects.create(title=title, slug=slug)
            lesson.quiz = quiz_obj
            lesson.save()

        return JsonResponse({
            'id': lesson.id,
            'title': lesson.title,
            'type': lesson.type,
            'order': lesson.order,
            'video_url': lesson.video_url,
            'content': lesson.content,
            'release_date': lesson.release_date.strftime('%Y-%m-%dT%H:%M') if lesson.release_date else None,
            'days_after_enrollment': lesson.days_after_enrollment,
            'quiz_id': lesson.quiz_id,
            'transcript': lesson.transcript,
        })

@method_decorator(csrf_exempt, name='dispatch')
class LessonUpdateView(StaffRequiredMixin, View):
    def post(self, request, lesson_id):
        lesson = get_object_or_404(Lesson, id=lesson_id)
        data = json.loads(request.body)
        
        if 'title' in data: lesson.title = data['title']
        if 'type' in data: lesson.type = data['type']
        if 'video_url' in data: lesson.video_url = data['video_url']
        if 'content' in data: lesson.content = data['content']
        if 'transcript' in data: lesson.transcript = data['transcript']
        if 'days_after_enrollment' in data: 
            # Handle empty string or None
            val = data['days_after_enrollment']
            lesson.days_after_enrollment = int(val) if val not in [None, ''] else None
        
        if 'release_date' in data:
            rd = data['release_date']
            if rd:
                try:
                    # Handle front-end format (sometimes 'YYYY-MM-DDTHH:MM')
                    lesson.release_date = datetime.fromisoformat(rd)
                except ValueError:
                    lesson.release_date = None
            else:
                lesson.release_date = None
        
        # Auto-create Quiz when lesson type changes to 'quiz'
        if lesson.type == 'quiz' and not lesson.quiz:
            base_slug = slugify(lesson.title) or 'quiz'
            slug = base_slug
            counter = 1
            while Quiz.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            quiz_obj = Quiz.objects.create(title=lesson.title, slug=slug)
            lesson.quiz = quiz_obj

        lesson.save()
        return JsonResponse({'status': 'success', 'quiz_id': lesson.quiz_id})

@method_decorator(csrf_exempt, name='dispatch')
class LessonDeleteView(StaffRequiredMixin, View):
    def post(self, request, lesson_id):
        lesson = get_object_or_404(Lesson, id=lesson_id)
        lesson.delete()
        return JsonResponse({'status': 'success'})

@method_decorator(csrf_exempt, name='dispatch')
class ReorderView(StaffRequiredMixin, View):
    def post(self, request):
        """
        Expects:
        {
            'modules': [ { 'id': 1, 'order': 0 }, ... ],
            'lessons': [ { 'id': 10, 'order': 0, 'module_id': 1 }, ... ]
        }
        """
        data = json.loads(request.body)
        
        if 'modules' in data:
            for item in data['modules']:
                Module.objects.filter(id=item['id']).update(order=item['order'])
        
        if 'lessons' in data:
            for item in data['lessons']:
                updates = {'order': item['order']}
                if 'module_id' in item:
                    updates['module_id'] = item['module_id']
                Lesson.objects.filter(id=item['id']).update(**updates)
                
        return JsonResponse({'status': 'success'})

@method_decorator(csrf_exempt, name='dispatch')
class CourseSettingsUpdateView(StaffRequiredMixin, View):
    def post(self, request, course_slug):
        course = get_object_or_404(Course, slug=course_slug)
        data = json.loads(request.body)
        if 'is_sequential' in data:
            course.is_sequential = data['is_sequential']
        
        if 'min_video_percentage' in data:
            course.min_video_percentage = int(data['min_video_percentage'])
            
        if 'is_video_strict' in data:
            course.is_video_strict = data['is_video_strict']

        if 'color_nav_bg' in data:
            course.color_nav_bg = data['color_nav_bg']
        if 'color_text' in data:
            course.color_text = data['color_text']
        if 'color_accent' in data:
            course.color_accent = data['color_accent']
        if 'color_border' in data:
            course.color_border = data['color_border']
        if 'color_hover' in data:
            course.color_hover = data['color_hover']

        course.save()
        return JsonResponse({'status': 'success'})

from .ai_service import AIService

@method_decorator(csrf_exempt, name='dispatch')
class CourseChatView(LoginRequiredMixin, View):
    def post(self, request):
        data = json.loads(request.body)
        user_message = data.get('message')
        lesson_id = data.get('lesson_id')
        
        if not user_message or not lesson_id:
            return JsonResponse({'error': 'Message and Lesson ID are required'}, status=400)
            
        lesson = get_object_or_404(Lesson, id=lesson_id)
        course = lesson.module.course
        
        # Extract context
        # Priorizamos: Transcripción > Contenido > Descripción del curso
        context_parts = []
        if lesson.transcript:
            context_parts.append(f"TRANSCRIPCIÓN DEL VIDEO:\n{lesson.transcript}")
        if lesson.content:
            context_parts.append(f"CONTENIDO DE LA LECCIÓN:\n{lesson.content}")
        if not context_parts:
            context_parts.append(f"DESCRIPCIÓN GENERAL DEL CURSO:\n{course.description}")
            
        context_content = "\n\n".join(context_parts)
        
        ai_service = AIService()
        response = ai_service.get_response(
            user_message=user_message,
            context_title=lesson.title,
            context_content=context_content,
            tutor_name=course.tutor_name
        )
        
        return JsonResponse({'response': response})
