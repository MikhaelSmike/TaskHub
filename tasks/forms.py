# tasks/forms.py
from django import forms
from django.core.exceptions import ValidationError
from .models import Task, Answer, Vote
from users.models import Subject
from django.utils import timezone


# class TaskForm(forms.ModelForm):
#     subject = forms.ModelChoiceField(
#         queryset=Subject.objects.all(),
#         empty_label="Select a subject",
#         widget=forms.Select(attrs={
#             'class': 'w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
#         })
#     )
    
#     due_date = forms.DateTimeField(
#         required=False,
#         widget=forms.DateTimeInput(attrs={
#             'type': 'datetime-local',
#             'class': 'w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
#         })
#     )
    
#     class Meta:
#         model = Task
#         fields = ['title', 'description', 'subject', 'grade', 'points_offered', 'due_date']
#         widgets = {
#             'title': forms.TextInput(attrs={
#                 'class': 'w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
#                 'placeholder': 'What help do you need?'
#             }),
#             'description': forms.Textarea(attrs={
#                 'class': 'w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
#                 'placeholder': 'Explain your question in detail...',
#                 'rows': 6
#             }),
#             'grade': forms.NumberInput(attrs={
#                 'class': 'w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
#                 'min': 1,
#                 'max': 12
#             }),
#             'points_offered': forms.NumberInput(attrs={
#                 'class': 'w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
#                 'min': 1,
#                 'max': 100
#             }),
#         }
    
#     def __init__(self, *args, **kwargs):
#         self.user = kwargs.pop('user', None)
#         super().__init__(*args, **kwargs)
#         if self.user and hasattr(self.user, 'learner'):
#             self.fields['grade'].initial = self.user.learner.grade
    
#     def clean_due_date(self):
#         due_date = self.cleaned_data.get('due_date')
#         if due_date and due_date <= timezone.now():
#             raise ValidationError("Due date must be in the future.")
#         return due_date
    
#     def clean_points_offered(self):
#         points = self.cleaned_data.get('points_offered')
#         if self.user and hasattr(self.user, 'learner'):
#             if points > self.user.learner.points:
#                 raise ValidationError(f"You only have {self.user.learner.points} points available.")
#         return points


class TaskForm(forms.ModelForm):
    subject = forms.ModelChoiceField(
        queryset=Subject.objects.all(),
        empty_label="Select a subject",
        widget=forms.Select(attrs={
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        })
    )
    
    due_date = forms.DateTimeField(
        required=False,
        widget=forms.DateTimeInput(attrs={
            'type': 'datetime-local',
            'class': 'w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500'
        })
    )
    
    class Meta:
        model = Task
        fields = ['title', 'description', 'subject', 'grade', 'points_offered', 'max_answers', 'due_date']  # Added max_answers
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
                'placeholder': 'What help do you need?'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
                'placeholder': 'Explain your question in detail...',
                'rows': 6
            }),
            'grade': forms.NumberInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
                'min': 1,
                'max': 12
            }),
            'points_offered': forms.NumberInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
                'min': 1,
                'max': 100
            }),
            'max_answers': forms.NumberInput(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
                'min': 1,
                'max': 10,
                'value': 3
            }),
        }
    
    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if self.user and hasattr(self.user, 'learner'):
            self.fields['grade'].initial = self.user.learner.grade
    
    def clean_due_date(self):
        due_date = self.cleaned_data.get('due_date')
        if due_date and due_date <= timezone.now():
            raise ValidationError("Due date must be in the future.")
        return due_date
    
    def clean_points_offered(self):
        points = self.cleaned_data.get('points_offered')
        if self.user and hasattr(self.user, 'learner'):
            if points > self.user.learner.points:
                raise ValidationError(f"You only have {self.user.learner.points} points available.")
        return points

class AnswerForm(forms.ModelForm):
    class Meta:
        model = Answer
        fields = ['content']
        widgets = {
            'content': forms.Textarea(attrs={
                'class': 'w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500',
                'placeholder': 'Write your answer here...',
                'rows': 4
            }),
        }