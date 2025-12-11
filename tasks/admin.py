# tasks/admin.py
from django.contrib import admin
from .models import Task, Answer, Vote

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('title', 'subject', 'grade', 'created_by', 'status', 'points_offered', 'max_answers', 'get_answers_count', 'created_at')
    list_filter = ('status', 'subject', 'grade', 'created_at', 'max_answers')
    search_fields = ('title', 'description', 'created_by__user__username')
    readonly_fields = ('created_at', 'updated_at', 'get_answers_count')
    fieldsets = (
        ('Task Details', {
            'fields': ('title', 'description', 'subject', 'grade')
        }),
        ('Limits & Points', {
            'fields': ('status', 'points_offered', 'max_answers', 'created_by')
        }),
        ('Dates', {
            'fields': ('due_date', 'created_at', 'updated_at')
        }),
    )
    
    def get_answers_count(self, obj):
        return obj.answers.filter(is_active=True).count()
    get_answers_count.short_description = 'Answers'


@admin.register(Answer)
class AnswerAdmin(admin.ModelAdmin):
    list_display = ('task', 'author', 'is_best_answer', 'upvotes', 'downvotes', 'created_at')
    list_filter = ('is_best_answer', 'is_active', 'created_at')
    search_fields = ('content', 'task__title', 'author__user__username')
    readonly_fields = ('created_at', 'updated_at')


@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    list_display = ('answer', 'voter', 'vote_type', 'created_at')
    list_filter = ('vote_type', 'created_at')
    search_fields = ('answer__content', 'voter__user__username')
    
