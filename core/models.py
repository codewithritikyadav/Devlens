from django.db import models
from django.contrib.auth.models import User


class CodeReview(models.Model):

    LANGUAGE_CHOICES = [
        ('Python', 'Python'),
        ('JavaScript', 'JavaScript'),
        ('Java', 'Java'),
        ('C', 'C'),
        ('C++', 'C++'),
        ('HTML / CSS', 'HTML / CSS'),
        ('SQL', 'SQL'),
        ('TypeScript', 'TypeScript'),
        ('PHP', 'PHP'),
        ('Go', 'Go'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE)
    language = models.CharField(max_length=50, choices=LANGUAGE_CHOICES)
    code = models.TextField()
    ai_result = models.TextField()
    score = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} - {self.language} ({self.created_at.strftime('%Y-%m-%d %H:%M')})"


class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(blank=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    total_reviews = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} Profile"