# tasks/models.py
from django.db import models
from django.core.validators import MinValueValidator, MaxValueValidator
from django.conf import settings
from users.models import Subject, Learner


class Task(models.Model):
    STATUS_CHOICES = [
        ('open', 'Open'),
        ('closed', 'Closed'),
    ]
    
    title = models.CharField(max_length=200)
    description = models.TextField()
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='tasks')
    grade = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(12)])
    created_by = models.ForeignKey(Learner, on_delete=models.CASCADE, related_name='tasks_posted')
    points_offered = models.IntegerField(
        default=10, 
        validators=[MinValueValidator(1), MaxValueValidator(100)]
    )
    max_answers = models.IntegerField(default=3, validators=[MinValueValidator(1), MaxValueValidator(10)])
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='open')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    due_date = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.get_status_display()}"
    
    def get_answers_count(self):
        return self.answers.filter(is_active=True).count()
    
    def get_has_best_answer(self):
        return self.answers.filter(is_best_answer=True, is_active=True).exists()
    
    def get_available_answer_slots(self):
        answered_users_count = self.answers.filter(is_active=True).values('author').distinct().count()
        return max(0, self.max_answers - answered_users_count)
    
    def is_accepting_answers(self):
        if self.status == 'closed':
            return False
        
        if self.due_date and timezone.now() > self.due_date:
            self.status = 'closed'
            self.save(update_fields=['status', 'updated_at'])
            return False
        
        answered_users_count = self.answers.filter(is_active=True).values('author').distinct().count()
        if answered_users_count >= self.max_answers:
            self.status = 'closed'
            self.save(update_fields=['status', 'updated_at'])
            return False
        
        return True
    

class Answer(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='answers')
    author = models.ForeignKey(Learner, on_delete=models.CASCADE, related_name='answers_posted')
    content = models.TextField()
    is_best_answer = models.BooleanField(default=False)
    upvotes = models.IntegerField(default=0)
    downvotes = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-is_best_answer', '-upvotes', 'created_at']
        indexes = [
            models.Index(fields=['task', 'is_best_answer']),
            models.Index(fields=['author', 'created_at']),
        ]
    
    def __str__(self):
        return f"Answer to {self.task.title}"
    
    def vote_score(self):
        return self.upvotes - self.downvotes
    
    def get_total_votes(self):
        return self.upvotes + self.downvotes


class Vote(models.Model):
    VOTE_TYPES = [
        ('up', 'Upvote'),
        ('down', 'Downvote'),
    ]
    
    answer = models.ForeignKey(Answer, on_delete=models.CASCADE, related_name='votes')
    voter = models.ForeignKey(Learner, on_delete=models.CASCADE, related_name='votes_given')
    vote_type = models.CharField(max_length=4, choices=VOTE_TYPES)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ['answer', 'voter']
    
    def __str__(self):
        return f"{self.voter.user.username} voted {self.vote_type} on answer #{self.answer.id}"
