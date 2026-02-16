from django.db import models

from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    organization = models.ForeignKey(
        'organizations.Organization',
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='users',
        verbose_name="Organización"
    )
    is_student = models.BooleanField("¿Es Estudiante?", default=False)
    is_instructor = models.BooleanField("¿Es Instructor?", default=False)
    is_org_admin = models.BooleanField("¿Es Supervisor de Organización?", default=False)
    
    def __str__(self):
        if self.organization:
            return f"{self.username} ({self.organization.name})"
        return self.username
