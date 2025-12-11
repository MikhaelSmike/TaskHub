from django.contrib import admin
from .models import Subject, Learner

@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)
    ordering = ('name',)
    
@admin.register(Learner)
class LearnerAdmin(admin.ModelAdmin):
    list_display = ('user', 'grade', 'points', 'is_active', 'created_at')
    list_filter = ('grade', 'is_active', 'subjects')
    search_fields = ('user__username', 'user__first_name', 'user__last_name', 'school')
    ordering = ('-created_at',)
    filter_horizontal = ('subjects',)
