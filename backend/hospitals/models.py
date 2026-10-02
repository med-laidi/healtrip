from django.db import models

# Create your models here.
class Hospital(models.Model):
    name = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    country = models.CharField(max_length=100, default='Saudi Arabia')
    address = models.TextField()
    emergency_available = models.BooleanField(default=False)
    phone = models.CharField(max_length=20, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    def __str__(self):
        return self.name