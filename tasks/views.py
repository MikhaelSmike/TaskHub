from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Count
from django.core.paginator import Paginator
from django.utils import timezone
from .models import Task, Answer, Vote
from .forms import TaskForm, AnswerForm
from users.models import Learner
from django.db import transaction


@login_required
def taskList(request):
    status = request.GET.get('status', '')
    subject_id = request.GET.get('subject', '')
    grade = request.GET.get('grade', '')
    search = request.GET.get('search', '')
    
    tasks = Task.objects.all()
    
    if status:
        tasks = tasks.filter(status=status)
    if subject_id:
        tasks = tasks.filter(subject_id=subject_id)
    if grade:
        tasks = tasks.filter(grade=grade)
    if search:
        tasks = tasks.filter(
            Q(title__icontains=search) |
            Q(description__icontains=search) |
            Q(subject__name__icontains=search)
        )
    
    user_grade = request.user.learner.grade if hasattr(request.user, 'learner') else None
    
    from users.models import Subject
    subjects = Subject.objects.all()
    
    paginator = Paginator(tasks, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'status': status,
        'subject_id': subject_id,
        'grade': grade,
        'search': search,
        'subjects': subjects,
        'user_grade': user_grade,
        'status_choices': Task.STATUS_CHOICES,
    }
    return render(request, 'tasks/tasks.html', context)


@login_required
def createTask(request):
    if request.method == 'POST':
        form = TaskForm(request.POST, user=request.user)
        if form.is_valid():
            with transaction.atomic():
                task = form.save(commit=False)
                task.created_by = request.user.learner
                
                if task.points_offered > request.user.learner.points:
                    messages.error(request, "You don't have enough points to offer this reward.")
                    return render(request, 'tasks/create.html', {'form': form})
                
                task.save()
                
                learner = request.user.learner
                learner.points -= task.points_offered
                learner.save()
                
                messages.success(request, "Task created successfully!")
                return redirect('tasks:task_detail', task_id=task.id)
    else:
        form = TaskForm(user=request.user)
    
    return render(request, 'tasks/create.html', {'form': form})


@login_required
def taskDetail(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    answers = task.answers.filter(is_active=True).order_by('-is_best_answer', '-upvotes', 'created_at')
    
    has_answered = False
    if request.user.is_authenticated and hasattr(request.user, 'learner'):
        has_answered = answers.filter(author=request.user.learner).exists()
    
    user_votes = {}
    if request.user.is_authenticated and hasattr(request.user, 'learner'):
        votes = Vote.objects.filter(
            voter=request.user.learner,
            answer__in=answers
        )
        user_votes = {vote.answer_id: vote.vote_type for vote in votes}
    
    related_tasks = Task.objects.filter(
        subject=task.subject,
        grade=task.grade,
        status='open'
    ).exclude(id=task.id).order_by('-created_at')[:3]
    
    answer_form = AnswerForm() if not has_answered else None
    
    context = {
        'task': task,
        'answers': answers,
        'answer_form': answer_form,
        'has_answered': has_answered,
        'user_votes': user_votes,
        'can_close': request.user.learner == task.created_by,
        'can_mark_best': request.user.learner == task.created_by and task.status == 'answered',
        'related_tasks': related_tasks,  # Add this line
    }
    
    return render(request, 'tasks/detail.html', context)


@login_required
def createAnswer(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    
    if not task.is_accepting_answers():
        messages.error(request, "This task is no longer accepting answers.")
        return redirect('tasks:task_detail', task_id=task.id)
    
    if task.answers.filter(author=request.user.learner, is_active=True).exists():
        messages.warning(request, "You have already answered this question.")
        return redirect('tasks:task_detail', task_id=task.id)
    
    if request.user.learner == task.created_by:
        messages.error(request, "You cannot answer your own question.")
        return redirect('tasks:task_detail', task_id=task.id)
    
    if request.method == 'POST':
        form = AnswerForm(request.POST)
        if form.is_valid():
            answer = form.save(commit=False)
            answer.task = task
            answer.author = request.user.learner
            answer.save()
            
            messages.success(request, "Your answer has been posted!")
            
            answered_users_count = task.answers.filter(is_active=True).values('author').distinct().count()
            if answered_users_count >= task.max_answers:
                messages.info(request, f"This question has reached its maximum of {task.max_answers} answers.")
            
            return redirect('tasks:task_detail', task_id=task.id)
    
    return redirect('tasks:task_detail', task_id=task.id)


@login_required
def markBestAnswer(request, answer_id):
    answer = get_object_or_404(Answer, id=answer_id)
    task = answer.task
    
    if request.user.learner != task.created_by:
        messages.error(request, "Only the task creator can mark best answers.")
        return redirect('tasks:task_detail', task_id=task.id)
    
    existing_best = task.answers.filter(is_best_answer=True, is_active=True).first()
    if existing_best:
        existing_best.is_best_answer = False
        existing_best.save()
    
    answer.is_best_answer = True
    answer.save()
    
    with transaction.atomic():
        answer_author = answer.author
        answer_author.points += task.points_offered
        answer_author.save()
        
        task.status = 'closed'
        task.save(update_fields=['status', 'updated_at'])
    
    messages.success(
        request, 
        f"Best answer selected! {task.points_offered} points awarded to {answer_author.user.username}."
    )
    return redirect('tasks:task_detail', task_id=task.id)


@login_required
def closeTask(request, task_id):
    task = get_object_or_404(Task, id=task_id)
    
    if request.user.learner != task.created_by:
        messages.error(request, "You can only close your own tasks.")
        return redirect('tasks:task_detail', task_id=task.id)
    
    if task.status == 'closed':
        messages.warning(request, "This task is already closed.")
        return redirect('tasks:task_detail', task_id=task.id)
    
    task.status = 'closed'
    task.save(update_fields=['status', 'updated_at'])
    messages.success(request, "Task closed successfully.")
    return redirect('tasks:task_detail', task_id=task.id)


@login_required
def voteAnswer(request, answer_id, vote_type):
    if vote_type not in ['up', 'down']:
        messages.error(request, "Invalid vote type.")
        return redirect('tasks:task_list')
    
    answer = get_object_or_404(Answer, id=answer_id)
    
    if answer.author == request.user.learner:
        messages.error(request, "You cannot vote on your own answer.")
        return redirect('tasks:task_detail', task_id=answer.task.id)
    
    existing_vote = Vote.objects.filter(answer=answer, voter=request.user.learner).first()
    
    with transaction.atomic():
        if existing_vote:
            if existing_vote.vote_type == 'up':
                answer.upvotes -= 1
            else:
                answer.downvotes -= 1
            
            if existing_vote.vote_type == vote_type:
                existing_vote.delete()
                answer.save()
                messages.info(request, "Your vote has been removed.")
            else:
                existing_vote.vote_type = vote_type
                existing_vote.save()
                
                if vote_type == 'up':
                    answer.upvotes += 1
                else:
                    answer.downvotes += 1
                
                answer.save()
                messages.success(request, "Your vote has been updated.")
        else:
            Vote.objects.create(
                answer=answer,
                voter=request.user.learner,
                vote_type=vote_type
            )
            
            if vote_type == 'up':
                answer.upvotes += 1
            else:
                answer.downvotes += 1
            
            answer.save()
            messages.success(request, "Your vote has been recorded.")
    
    return redirect('tasks:task_detail', task_id=answer.task.id)


@login_required
def myTasks(request):
    tasks = Task.objects.filter(created_by=request.user.learner).order_by('-created_at')
    
    status = request.GET.get('status', '')
    if status:
        tasks = tasks.filter(status=status)
    
    counts = {
        'total': Task.objects.filter(created_by=request.user.learner).count(),
        'open': Task.objects.filter(created_by=request.user.learner, status='open').count(),
        'answered': Task.objects.filter(created_by=request.user.learner).exclude(answers__isnull=True).distinct().count(),
        'closed': Task.objects.filter(created_by=request.user.learner, status='closed').count(),
    }
    
    context = {
        'tasks': tasks,
        'current_status': status,
        'counts': counts,
    }
    
    return render(request, 'tasks/mytasks.html', context)

# tasks/views.py - My Answers View
@login_required
def myAnswers(request):
    answers = Answer.objects.filter(author=request.user.learner, is_active=True).order_by('-created_at')
    
    best_answers_count = answers.filter(is_best_answer=True).count()
    
    total_points_earned = 0
    for answer in answers.filter(is_best_answer=True):
        total_points_earned += answer.task.points_offered
    
    context = {
        'answers': answers,
        'best_answers_count': best_answers_count,
        'total_points_earned': total_points_earned,
    }
    
    return render(request, 'tasks/myanswers.html', context)