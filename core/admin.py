from django.contrib import admin
from .models import CodeReview, UserProfile

@admin.register(CodeReview)
class CodeReviewAdmin(admin.ModelAdmin):
    list_display = ['user', 'language', 'score', 'created_at']
    list_filter = ['language', 'created_at']
    search_fields = ['user__username', 'language']

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'total_reviews', 'created_at']
    search_fields = ['user__username']