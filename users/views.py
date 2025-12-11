from django.shortcuts import render, redirect
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegistrationForm, LoginForm, ProfileForm
from .models import Learner
from django.core.paginator import Paginator
from django.db.models import Q
from django.utils import timezone
from datetime import timedelta
from tasks.models import Task, Answer


def home(request):
    if request.user.is_authenticated:
        return redirect('users:dashboard')
    
    return render(request, 'users/home.html')


def registerUser(request):
    if request.user.is_authenticated:
        return redirect('users:dashboard')
    
    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            
            login(request, user)
            
            learner = user.learner
            learner.profile_completion = learner.calculate_profile_completion()
            learner.save()
            
            messages.success(request, f'Welcome to TaskHub, {user.username}! You have 100 starting points.')
            return redirect('users:complete_profile')
    else:
        form = RegistrationForm()
    context = {
        'form': form
    }
    return render(request, 'users/register.html', context)


def loginUser(request):
    if request.user.is_authenticated:
        return redirect('users:dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            
            if user is not None:
                login(request, user)
                messages.success(request, f'Welcome back, {username}!')
                return redirect('users:dashboard')
    else:
        form = LoginForm()
        
    context = {
        'form': form
    }
    return render(request, 'users/login.html', context)


def logoutUser(request):
    logout(request)
    messages.info(request, 'You have been logged out.')
    return redirect('users:home')


@login_required
def completeProfile(request):
    learner = request.user.learner
    
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=learner)
        if form.is_valid():
            form.save()
            
            learner.profile_completion = learner.calculate_profile_completion()
            learner.save()
            messages.success(request, 'Profile updated successfully!')
            
            if learner.profile_completion >= 50:
                return redirect('users:dashboard')
            else:
                return redirect('users:complete_profile')
    else:
        form = ProfileForm(instance=learner)
    
    context = {
        'form': form,
        'learner': learner,
        'completion_percentage': learner.profile_completion,
    }
    return render(request, 'users/complete_profile.html', context)


def dashboard(request):
    learner = request.user.learner
    
    # Get top learners (excluding current user)
    top_learners = Learner.objects.exclude(user=request.user).order_by('-points')[:5]
    
    # Get user's rank
    all_learners = Learner.objects.order_by('-points')
    user_rank = None
    for idx, l in enumerate(all_learners, start=1):
        if l.user == request.user:
            user_rank = idx
            break
    
    # Get recent activity (last 7 days)
    seven_days_ago = timezone.now() - timedelta(days=7)
    
    # User's recent tasks
    recent_tasks = learner.tasks_posted.filter(created_at__gte=seven_days_ago).order_by('-created_at')[:3]
    
    # User's recent answers
    recent_answers = learner.answers_posted.filter(created_at__gte=seven_days_ago).order_by('-created_at')[:3]
    
    # Tasks where user received best answer
    best_answers_received = Answer.objects.filter(
        author=learner,
        is_best_answer=True,
        created_at__gte=seven_days_ago
    ).order_by('-created_at')[:3]
    
    # Combine all activities
    recent_activities = []
    
    for task in recent_tasks:
        recent_activities.append({
            'type': 'task_created',
            'object': task,
            'timestamp': task.created_at,
            'message': f'Asked: "{task.title}"',
            'icon': 'question',
            'color': 'blue'
        })
    
    for answer in recent_answers:
        recent_activities.append({
            'type': 'answer_posted',
            'object': answer,
            'timestamp': answer.created_at,
            'message': f'Answered: "{answer.task.title[:50]}{"..." if len(answer.task.title) > 50 else ""}"',
            'icon': 'answer',
            'color': 'green'
        })
    
    for answer in best_answers_received:
        recent_activities.append({
            'type': 'best_answer',
            'object': answer,
            'timestamp': answer.created_at,
            'message': f'Best answer! +{answer.task.points_offered} pts for "{answer.task.title[:40]}{"..." if len(answer.task.title) > 40 else ""}"',
            'icon': 'star',
            'color': 'yellow',
            'points': answer.task.points_offered
        })
    
    # Sort by timestamp (most recent first) and limit to 5
    recent_activities.sort(key=lambda x: x['timestamp'], reverse=True)
    recent_activities = recent_activities[:5]
    
    # Get user stats
    total_tasks = learner.tasks_posted.count()
    total_answers = learner.answers_posted.count()
    total_best_answers = learner.answers_posted.filter(is_best_answer=True).count()
    points_earned = sum(
        answer.task.points_offered 
        for answer in learner.answers_posted.filter(is_best_answer=True)
    )
    
    context = {
        'learner': learner,
        'top_learners': top_learners,
        'user_rank': user_rank,
        'recent_activities': recent_activities,
        'total_tasks': total_tasks,
        'total_answers': total_answers,
        'total_best_answers': total_best_answers,
        'points_earned': points_earned,
        'profile_completion': learner.profile_completion,
    }
    
    return render(request, 'users/dashboard.html', context)


@login_required
def profile(request):
    learner = request.user.learner
    
    if request.method == 'POST':
        form = ProfileForm(request.POST, request.FILES, instance=learner)
        if form.is_valid():
            form.save()
            
            learner.profile_completion = learner.calculate_profile_completion()
            learner.save()
            
            messages.success(request, 'Profile updated successfully!')
            return redirect('users:dashboard')
    else:
        form = ProfileForm(instance=learner)
    
    context = {
        'form': form,
        'learner': learner,
    }
    return render(request, 'users/profile.html', context)

@login_required
def leaderboard(request):
    grade_filter = request.GET.get('grade', '')
    search_query = request.GET.get('search', '')
    learners = Learner.objects.select_related('user').all()
    
    if grade_filter and grade_filter.isdigit():
        grade = int(grade_filter)
        if 1 <= grade <= 12:
            learners = learners.filter(grade=grade)
    
    if search_query:
        learners = learners.filter(
            Q(user__username__icontains=search_query) |
            Q(school__icontains=search_query)
        )
        
    learners = learners.order_by('-points', '-profile_completion', 'user__username')
    
    page_number = request.GET.get('page', 1)
    paginator = Paginator(learners, 20)
    page_obj = paginator.get_page(page_number)
    
    current_user_rank = None
    if request.user.is_authenticated:
        try:
            ordered_learners = list(learners)
            for idx, learner in enumerate(ordered_learners, start=1):
                if learner.user == request.user:
                    current_user_rank = idx
                    break
        except:
            pass
    
    grade_choices = [(str(i), f'Grade {i}') for i in range(1, 13)]
    
    context = {
        'page_obj': page_obj,
        'grade_filter': grade_filter,
        'search_query': search_query,
        'current_user_rank': current_user_rank,
        'grade_choices': grade_choices,
        'total_learners': paginator.count,
    }
    return render(request, 'users/leaderboard.html', context)

def userPoints(request):
    pass