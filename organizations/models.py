from django.db import models

class Organization(models.Model):
    SUBSCRIPTION_CHOICES = (
        ('b2b', 'Capacitación Laboral (B2B)'),
        ('school', 'Educación (Escuelas)'),
        ('personal', 'Personalizado'),
    )

    name = models.CharField("Nombre de la Organización", max_length=200)
    slug = models.SlugField("Slug", unique=True)
    logo = models.ImageField("Logo", upload_to='org_logos/', blank=True, null=True)
    subscription_type = models.CharField("Tipo de Suscripción", max_length=20, choices=SUBSCRIPTION_CHOICES, default='b2b')
    
    # White-labeling
    color_primary = models.CharField("Color Primario", max_length=7, default="#3b82f6")
    color_secondary = models.CharField("Color Secundario", max_length=7, default="#1f2937")
    
    is_active = models.BooleanField("Activa", default=True)
    created_at = models.DateTimeField("Creada el", auto_now_add=True)

    class Meta:
        verbose_name = "Organización"
        verbose_name_plural = "Organizaciones"

    def __str__(self):
        return self.name
