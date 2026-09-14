from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone

class User(AbstractUser): 
    otp = models.IntegerField(blank=True, null=True) 
    def __str__(self):
        return self.username

class numberplate(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=100, blank=True, null=True)
    userid = models.CharField(max_length=100, blank=True, null=True)
    file = models.CharField(max_length=255, blank=True, null=True)  
    cropped_image = models.CharField(max_length=255, blank=True, null=True)
    plate_text = models.CharField(max_length=100, blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.plate_text or 'Plate'} - {self.name or self.userid or 'Anonymous'} ({self.created_at.strftime('%Y-%m-%d %H:%M') if self.created_at else ''})"
