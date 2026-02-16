from django.db import models
from django.conf import settings
from django.utils.text import slugify

class Course(models.Model):
    title = models.CharField("Título", max_length=200)
    slug = models.SlugField("Slug", unique=True)
    description = models.TextField("Descripción")
    instructor = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='courses_taught',
        verbose_name="Instructor"
    )
    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete=models.CASCADE,
        related_name='courses',
        verbose_name="Organización",
        null=True,
        blank=True
    )
    created_at = models.DateTimeField("Creado el", auto_now_add=True)
    is_sequential = models.BooleanField(
        "¿Es secuencial?", 
        default=False, 
        help_text="Los módulos requieren completar el módulo anterior."
    )
    min_video_percentage = models.PositiveIntegerField(
        "Porcentaje mínimo de video",
        default=80, 
        help_text="Porcentaje mínimo de video que el usuario debe ver para completar."
    )
    is_video_strict = models.BooleanField(
        "Restricción de video estricta", 
        default=True, 
        help_text="Obligar al usuario a ver el video sin adelantar."
    )

    # --- Color Palette Fields ---
    color_nav_bg = models.CharField(
        "Color de fondo de navegación",
        max_length=7, 
        default="#1f2937", 
        help_text="Color de fondo para la navegación y cabeceras (Hex)."
    )
    color_text = models.CharField(
        "Color de texto",
        max_length=7, 
        default="#ffffff", 
        help_text="Color del texto principal en áreas coloreadas (Hex)."
    )
    color_accent = models.CharField(
        "Color de acento",
        max_length=7, 
        default="#ef4444", 
        help_text="Color para énfasis, botones y estados activos (Hex)."
    )
    color_border = models.CharField(
        "Color de borde",
        max_length=7,
        default="#e2e8f0",
        help_text="Color de bordes y separadores (Hex)."
    )
    color_hover = models.CharField(
        "Color al pasar el mouse",
        max_length=7,
        default="#f1f5f9",
        help_text="Color de fondo al pasar el mouse (Hover) (Hex)."
    )

    # --- Tutor Customization ---
    tutor_name = models.CharField(
        "Nombre del tutor",
        max_length=100, 
        blank=True, 
        null=True, 
        help_text="Nombre del tutor (ej. Carolina). Si se deja vacío, se usará 'el Profesor'."
    )
    tutor_image = models.ImageField(
        "Imagen del tutor",
        upload_to='tutors/', 
        blank=True, 
        null=True, 
        help_text="Imagen del tutor para el chat."
    )
    
    class Meta:
        verbose_name = "Curso"
        verbose_name_plural = "Cursos"

    def __str__(self):
        return self.title
    
    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('courses:detail', kwargs={'slug': self.slug})
    
    def get_total_lessons(self):
        """Get total number of lessons in this course"""
        return Lesson.objects.filter(module__course=self).count()
    
    def get_user_progress(self, user):
        """Get user's progress percentage for this course"""
        if not user or not user.is_authenticated:
            return 0
            
        total_lessons = self.get_total_lessons()
        if total_lessons == 0:
            return 0
        
        completed_lessons = LessonProgress.objects.filter(
            user=user,
            lesson__module__course=self,
            completed=True
        ).count()
        
        return int((completed_lessons / total_lessons) * 100)

class Module(models.Model):
    course = models.ForeignKey(
        Course, 
        on_delete=models.CASCADE, 
        related_name='modules',
        verbose_name="Curso"
    )
    title = models.CharField("Título", max_length=200)
    order = models.IntegerField("Orden", default=0)
    
    class Meta:
        ordering = ['order']
        verbose_name = "Módulo"
        verbose_name_plural = "Módulos"
    
    def __str__(self):
        return f"{self.course.title} - {self.title}"

class Lesson(models.Model):
    LESSON_TYPES = (
        ('video', 'Video'),
        ('article', 'Artículo'),
        ('quiz', 'Cuestionario'),
    )
    
    module = models.ForeignKey(
        Module, 
        on_delete=models.CASCADE, 
        related_name='lessons',
        verbose_name="Módulo"
    )
    title = models.CharField("Título", max_length=200)
    content = models.TextField("Contenido", blank=True)
    type = models.CharField("Tipo", max_length=10, choices=LESSON_TYPES, default='article')
    order = models.IntegerField("Orden", default=0)
    
    # For video lessons
    video_url = models.URLField("URL del Video", blank=True, null=True, help_text="URL para lecciones de Video")
    
    # For quiz lessons
    quiz = models.ForeignKey(
        'quizzes.Quiz', 
        on_delete=models.SET_NULL, 
        blank=True, 
        null=True, 
        help_text="Cuestionario para lecciones de tipo Cuestionario",
        verbose_name="Cuestionario"
    )

    # Transcript for video lessons
    transcript = models.TextField(
        "Transcripción", 
        blank=True, 
        null=True, 
        help_text="Transcripción opcional del video para la IA y los alumnos"
    )

    # Content Drip fields
    release_date = models.DateTimeField(
        "Fecha de liberación", 
        null=True, 
        blank=True, 
        help_text="Fecha y hora específica para liberar esta lección"
    )
    days_after_enrollment = models.PositiveIntegerField(
        "Días después de inscripción", 
        null=True, 
        blank=True, 
        help_text="Días después de la inscripción para liberar esta lección"
    )
    
    # Duration for the lesson (e.g., video length)
    duration = models.DurationField(
        "Duración", 
        null=True, 
        blank=True, 
        help_text="Duración de la lección (ej. 00:05:00)"
    )
    
    def get_embed_url(self):
        """Convert video URL to embeddable format"""
        if not self.video_url:
            return ""
        
        if 'youtube.com' in self.video_url or 'youtu.be' in self.video_url:
            # YouTube
            if 'watch?v=' in self.video_url:
                return self.video_url.replace('watch?v=', 'embed/')
            elif 'youtu.be/' in self.video_url:
                 return self.video_url.replace('youtu.be/', 'www.youtube.com/embed/')
            return self.video_url
        
        elif 'vimeo.com' in self.video_url:
            # Vimeo
            # Convert vimeo.com/123456 to player.vimeo.com/video/123456
            if 'player.vimeo.com' not in self.video_url:
                 return self.video_url.replace('vimeo.com/', 'player.vimeo.com/video/')
            return self.video_url
        
        return self.video_url
    
    def get_video_provider(self):
        if not self.video_url: return None
        if 'youtube.com' in self.video_url or 'youtu.be' in self.video_url: return 'youtube'
        if 'vimeo.com' in self.video_url: return 'vimeo'
        if 'genially.com' in self.video_url or 'genial.ly' in self.video_url: return 'genially'
        return 'other'
    
    def is_plyr_compatible(self):
        """Check if video can be played with Plyr"""
        provider = self.get_video_provider()
        if provider in ['youtube', 'vimeo']: return True
        # Check for direct file extensions
        if self.video_url and (self.video_url.endswith('.mp4') or self.video_url.endswith('.webm')): return True
        return False
    
    def is_genially(self):
        """Check if this is a Genially embed"""
        return self.get_video_provider() == 'genially'
    
    def is_html5_video(self):
        """Check if this is a direct HTML5 video file"""
        if not self.video_url: return False
        if self.video_url.endswith('.mp4') or self.video_url.endswith('.webm'): return True
        return False
    
    def get_youtube_id(self):
        """Extract YouTube video ID from URL"""
        if not self.video_url: return ""
        
        if 'youtu.be/' in self.video_url:
             return self.video_url.split('youtu.be/')[1].split('?')[0]
        
        if 'youtube.com' in self.video_url:
            if 'watch?v=' in self.video_url:
                return self.video_url.split('watch?v=')[1].split('&')[0]
            if 'embed/' in self.video_url:
                return self.video_url.split('embed/')[1].split('?')[0]
        
        return ""
    
    class Meta:
        ordering = ['order']
        verbose_name = "Lección"
        verbose_name_plural = "Lecciones"

    def get_absolute_url(self):
        from django.urls import reverse
        return reverse('courses:lesson_detail', kwargs={'course_slug': self.module.course.slug, 'lesson_id': self.id})

    def __str__(self):
        return f"{self.module.title} - {self.title}"
    
    def is_completed_by(self, user):
        """Check if this lesson is completed by the user"""
        if not user or not user.is_authenticated:
            return False
        return LessonProgress.objects.filter(
            user=user,
            lesson=self,
            completed=True
        ).exists()


class LessonProgress(models.Model):
    """Track user progress for each lesson"""
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='lesson_progress',
        verbose_name="Usuario"
    )
    lesson = models.ForeignKey(
        Lesson, 
        on_delete=models.CASCADE, 
        related_name='progress',
        verbose_name="Lección"
    )
    completed = models.BooleanField("Completado", default=False)
    completed_at = models.DateTimeField("Completado el", null=True, blank=True)
    
    class Meta:
        unique_together = ('user', 'lesson')
        verbose_name = "Progreso de lección"
        verbose_name_plural = "Progreso de lecciones"
    
    def __str__(self):
        return f"{self.user.username} - {self.lesson.title} - {'✓' if self.completed else '✗'}"


class Enrollment(models.Model):
    """
    Tracks when a user started a course.
    Used for 'Content Drip' to unlock lessons X days after enrollment.
    """
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL, 
        on_delete=models.CASCADE, 
        related_name='enrollments',
        verbose_name="Usuario"
    )
    course = models.ForeignKey(
        Course, 
        on_delete=models.CASCADE, 
        related_name='enrollments',
        verbose_name="Curso"
    )
    date_enrolled = models.DateTimeField("Fecha de inscripción", auto_now_add=True)
    
    class Meta:
        unique_together = ('user', 'course')
        verbose_name = "Inscripción"
        verbose_name_plural = "Inscripciones"
        
    def __str__(self):
        return f"{self.user.username} - {self.course.title}"

