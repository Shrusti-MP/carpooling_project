from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models import Avg

class User(AbstractUser):
    ROLE_CHOICES = (
        ('driver', 'Driver'),
        ('rider', 'Rider'),
        ('both', 'Both'),
    )
    
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='both')
    phone_number = models.CharField(max_length=15, blank=True)
    profile_picture = models.ImageField(upload_to='profiles/', blank=True, null=True)
    date_of_birth = models.DateField(blank=True, null=True)
    address = models.TextField(blank=True)
    is_verified = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.username

    def get_full_name(self):
        return f"{self.first_name} {self.last_name}".strip() or self.username
    def get_driver_rating(self):
        """Get average rating as a driver"""
        from rides.models import Feedback
        rating_data = Feedback.objects.filter(driver=self).aggregate(
            avg_rating=Avg('rating'),
            total_reviews=models.Count('id')
        )
        return {
            'average': round(rating_data['avg_rating'] or 0, 1),
            'total': rating_data['total_reviews']
        }