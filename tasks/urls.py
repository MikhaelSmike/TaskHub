from django.urls import path
from . import views

app_name = 'tasks'

urlpatterns = [
    path('', views.taskList, name='task_list'),
    path('new/', views.createTask, name='create_task'),
    path('<int:task_id>/', views.taskDetail, name='task_detail'),
    path('<int:task_id>/answer/', views.createAnswer, name='create_answer'),
    path('<int:task_id>/close/', views.closeTask, name='close_task'),
    path('answer/<int:answer_id>/mark-best/', views.markBestAnswer, name='mark_best_answer'),
    path('answer/<int:answer_id>/vote/<str:vote_type>/', views.voteAnswer, name='vote_answer'),
    path('my-tasks/', views.myTasks, name='my_tasks'),
    path('my-answers/', views.myAnswers, name='my_answers'),
]
