from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import datetime
from django.db.models import F
from django.db import transaction

def avatarName(instance, filename):
    extension = filename.split('.')[-1]
    new_filename = f"{instance.user.username}.{extension}"

    return f"avatars/{new_filename}"

class TimeStamp(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True

class Subject(models.Model):
    name = models.CharField(max_length=20, unique=True)

    def __str__(self):
        return self.name
    
class Learner(TimeStamp):
    GRADE_CHOICES = [(i, f'Grade {i}') for i in range(1, 13)]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='learner')
    email = models.EmailField(blank=True, null=True)
    grade = models.IntegerField(choices=GRADE_CHOICES, blank=True, null=True)
    points = models.IntegerField(default=100)
    is_active = models.BooleanField(default=True)
    subjects = models.ManyToManyField(Subject, blank=True, related_name='learners')
    school = models.CharField(max_length=50, blank=True, null=True)
    avatar = models.ImageField(upload_to=avatarName, blank=True, null=True)
    birthday = models.DateField(blank=True, null=True)    
    profile_completion = models.IntegerField(default=0)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Learner'
        verbose_name_plural = 'Learners'
    
    def __str__(self):
        return self.user.username
    
    def calculate_profile_completion(self):
        total_score = 0
        max_score = 0
        
        fields_to_check = [
            ('email', 25),
            ('grade', 20),
            ('school', 15),
            ('avatar', 10),
            ('birthday', 10),
            ('subjects', 20)
        ]
        
        for field_name, weight in fields_to_check:
            max_score += weight
            
            if field_name == 'subjects':
                if self.subjects.exists():
                    total_score += weight
            elif field_name == 'avatar':
                if getattr(self, field_name):
                    total_score += weight
            else:
                if getattr(self, field_name):
                    total_score += weight
        
        if max_score > 0:
            completion_percentage = int((total_score / max_score) * 100)
        else:
            completion_percentage = 0
            
        return completion_percentage
    
    def update_profile_completion(self):
        percentage = self.calculate_profile_completion()
        Learner.objects.filter(pk=self.pk).update(profile_completion=percentage)
        
        return percentage
    
    def add_points(self, amount, reason=""):
        with transaction.atomic():
            Learner.objects.filter(pk=self.pk).update(points=F('points') + amount)
            self.refresh_from_db(fields=['points'])
        return self.points

    def deduct_points(self, amount, reason=""):
        with transaction.atomic():
            self.refresh_from_db(fields=['points'])
            if amount > self.points:
                raise ValueError("Insufficient points")
            Learner.objects.filter(pk=self.pk).update(points=F('points') - amount)
            self.refresh_from_db(fields=['points'])
        return self.points
    
    @property
    def display_name(self):
        if self.user.first_name and self.user.last_name:
            return f"{self.user.first_name} {self.user.last_name}"
        return self.user.username
    
    @property
    def age(self):
        if self.birthday:
            return datetime.datetime.now().year - self.birthday
        return None
    