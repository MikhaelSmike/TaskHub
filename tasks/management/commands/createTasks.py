# tasks/management/commands/create_sample_tasks.py
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
from tasks.models import Task, Answer
from users.models import Subject, Learner
from django.contrib.auth.models import User
import random

class Command(BaseCommand):
    help = 'Creates sample tasks and answers for testing'

    def handle(self, *args, **options):
        # Get or create subjects
        subjects = ['Mathematics', 'Science', 'English', 'History', 'Geography', 'Art', 'Music', 'Physical Education']
        subject_objs = []
        for subject_name in subjects:
            subject, created = Subject.objects.get_or_create(name=subject_name)
            subject_objs.append(subject)
        
        # Get all learners
        learners = list(Learner.objects.all())
        
        if len(learners) < 3:
            self.stdout.write(self.style.WARNING('Need at least 3 learners. Create more users first.'))
            return
        
        # Create sample tasks
        task_titles = [
            "Need help with algebra equation",
            "Science project about photosynthesis",
            "Book report for To Kill a Mockingbird",
            "History essay about World War II",
            "Geography map reading questions",
            "Art project color theory",
            "Music theory chord progression",
            "PE workout schedule help",
            "Math word problem solution",
            "Chemistry balancing equations"
        ]
        
        task_descriptions = [
            "I'm having trouble solving this equation: 2x + 5 = 17. Can someone explain the steps?",
            "I need to create a presentation about photosynthesis. What are the key points to include?",
            "Writing a book report for To Kill a Mockingbird. Need help with theme analysis.",
            "Essay about the causes of World War II. Looking for reliable sources.",
            "Need help reading topographic maps for my geography assignment.",
            "Working on a color theory project. Need examples of complementary colors.",
            "Struggling with chord progressions in music theory. Can someone explain I-IV-V?",
            "Creating a workout schedule for PE class. Need advice on balanced exercises.",
            "Word problem: A train leaves station A at 60 mph. Another leaves station B...",
            "Can't balance this chemical equation: H2 + O2 → H2O"
        ]
        
        statuses = ['open', 'answered', 'closed']
        
        # Create 20 sample tasks
        for i in range(20):
            task = Task.objects.create(
                title=random.choice(task_titles),
                description=random.choice(task_descriptions),
                subject=random.choice(subject_objs),
                grade=random.randint(1, 12),
                created_by=random.choice(learners),
                points_offered=random.randint(5, 50),
                status=random.choice(statuses),
                due_date=timezone.now() + timedelta(days=random.randint(1, 14))
            )
            
            # Create 0-3 answers for each task
            num_answers = random.randint(0, 3)
            for j in range(num_answers):
                answer_author = random.choice([l for l in learners if l != task.created_by])
                answer = Answer.objects.create(
                    task=task,
                    author=answer_author,
                    content=f"This is a sample answer #{j+1} for the task about {task.subject.name}.",
                    upvotes=random.randint(0, 10),
                    downvotes=random.randint(0, 3)
                )
            
            # Mark as answered if there are answers
            if num_answers > 0:
                task.status = 'answered'
                task.save()
            
            # Randomly mark one answer as best for some tasks
            if num_answers > 0 and random.choice([True, False]):
                best_answer = task.answers.first()
                best_answer.is_best_answer = True
                best_answer.save()
                task.status = 'closed'
                task.save()
        
        self.stdout.write(self.style.SUCCESS(f'Successfully created 20 sample tasks'))