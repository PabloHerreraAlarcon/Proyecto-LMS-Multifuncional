from django.db import models

from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    is_student = models.BooleanField("¿Es Estudiante?", default=False)
    is_instructor = models.BooleanField("¿Es Instructor?", default=False)
    
    def __str__(self):
        return self.username
