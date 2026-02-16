from django.contrib import admin
import nested_admin
from .models import Course, Module, Lesson, Enrollment

class LessonInline(nested_admin.NestedStackedInline):
    model = Lesson
    extra = 1
    fieldsets = (
        (None, {
            'fields': ('title', 'type', 'order')
        }),
        ('Contenido de Video', {
            'fields': ('video_url',),
            'description': "Pegue aquí el enlace de YouTube, Vimeo o MP4.",
        }),
        ('Contenido de Texto', {
            'fields': ('content',),
            'classes': ('collapse',),
        }),
        ('Evaluación', {
            'fields': ('quiz',),
        }),
        ('Liberación Programada (Content Drip)', {
            'fields': ('release_date', 'days_after_enrollment'),
            'description': "Configure el desbloqueo programado de esta lección.",
            'classes': ('collapse',),
        }),
    )

class ModuleInline(nested_admin.NestedStackedInline):
    model = Module
    inlines = [LessonInline]
    extra = 1

class ModuleAdmin(admin.ModelAdmin):
    inlines = [LessonInline]
    list_display = ['title', 'course', 'order']
    list_filter = ['course']

class CourseAdmin(nested_admin.NestedModelAdmin):
    list_display = ['title', 'instructor', 'created_at']
    prepopulated_fields = {"slug": ("title",)}
    inlines = [ModuleInline]
    fieldsets = (
        (None, {
            'fields': ('title', 'slug', 'description', 'instructor', 'is_sequential')
        }),
        ('Configuración de Video', {
            'fields': ('min_video_percentage', 'is_video_strict'),
            'classes': ('collapse',),
        }),
        ('Personalización de Diseño', {
            'fields': ('color_nav_bg', 'color_text', 'color_accent', 'tutor_name', 'tutor_image'),
            'description': "Seleccione los colores para la navegación y elementos visuales del curso, y personalice el tutor del chat.",
        }),
    )

class LessonAdmin(admin.ModelAdmin):
    list_display = ['title', 'module', 'type', 'order']
    list_filter = ['module__course', 'type']
    search_fields = ['title', 'content']
    list_editable = ['order', 'type']
    
    fieldsets = (
        (None, {
            'fields': ('module', 'title', 'type', 'order')
        }),
        ('Contenido de Video', {
            'fields': ('video_url',),
            'description': "Pegue aquí el enlace de YouTube, Vimeo o MP4.",
        }),
        ('Contenido de Texto', {
            'fields': ('content',),
            'classes': ('collapse',),
        }),
        ('Evaluación', {
            'fields': ('quiz',),
        }),
        ('Liberación Programada (Content Drip)', {
            'fields': ('release_date', 'days_after_enrollment'),
            'description': "Configure el desbloqueo programado de esta lección.",
            'classes': ('collapse',),
        }),
    )

admin.site.register(Course, CourseAdmin)
admin.site.register(Module, ModuleAdmin)
admin.site.register(Lesson, LessonAdmin)

# Register LessonProgress
from .models import LessonProgress

@admin.register(LessonProgress)
class LessonProgressAdmin(admin.ModelAdmin):
    list_display = ['user', 'lesson', 'completed', 'completed_at']
    list_filter = ['completed', 'lesson__module__course']
    search_fields = ['user__username', 'lesson__title']
    readonly_fields = ['completed_at']


@admin.register(Enrollment)
class EnrollmentAdmin(admin.ModelAdmin):
    list_display = ['user', 'course', 'date_enrolled']
    list_filter = ['course', 'date_enrolled']
    search_fields = ['user__username', 'course__title']
