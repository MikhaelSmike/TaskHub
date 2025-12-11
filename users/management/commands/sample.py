# users/management/commands/create_sample_data.py
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from users.models import Learner, Subject
import random
from datetime import date, timedelta

class Command(BaseCommand):
    help = 'Create sample learners for testing'
    
    def handle(self, *args, **options):
        # Create sample subjects
        subjects = ['Mathematics', 'Science', 'English', 'History', 'Geography', 'Computer Science']
        for subject_name in subjects:
            Subject.objects.get_or_create(name=subject_name)
        
        # Get all subjects
        all_subjects = list(Subject.objects.all())
        
        # Create sample learners
        sample_users = [
            {'username': 'mathwiz', 'grade': 10, 'points': 450, 'school': 'Lincoln High'},
            {'username': 'sciencepro', 'grade': 11, 'points': 380, 'school': 'Newton Academy'},
            {'username': 'bookworm', 'grade': 9, 'points': 320, 'school': 'Shakespeare Prep'},
            {'username': 'historybuff', 'grade': 12, 'points': 290, 'school': 'Washington High'},
            {'username': 'codingkid', 'grade': 8, 'points': 410, 'school': 'Tech Middle'},
            {'username': 'artlover', 'grade': 7, 'points': 275, 'school': 'Creative Arts School'},
            {'username': 'sportsfan', 'grade': 6, 'points': 230, 'school': 'Active Academy'},
            {'username': 'musician', 'grade': 10, 'points': 310, 'school': 'Harmony High'},
            {'username': 'physicsgeek', 'grade': 11, 'points': 395, 'school': 'Einstein High'},
            {'username': 'literature', 'grade': 10, 'points': 285, 'school': 'Poetry Academy'},
            {'username': 'chemwizard', 'grade': 12, 'points': 420, 'school': 'Chemistry Prep'},
            {'username': 'biologyfan', 'grade': 9, 'points': 305, 'school': 'Biology School'},
            {'username': 'geographynerd', 'grade': 8, 'points': 260, 'school': 'Global Academy'},
            {'username': 'codingmaster', 'grade': 11, 'points': 480, 'school': 'Code High'},
            {'username': 'mathgenius', 'grade': 12, 'points': 520, 'school': 'Calculus Academy'},
        ]
        
        for user_data in sample_users:
            # Create or get user
            user, created = User.objects.get_or_create(
                username=user_data['username'],
                defaults={
                    'email': f"{user_data['username']}@example.com",
                    'password': 'testpass123'
                }
            )
            
            if created:
                user.set_password('testpass123')
                user.save()
            
            # Create or update learner profile
            learner, learner_created = Learner.objects.update_or_create(
                user=user,
                defaults={
                    'grade': user_data['grade'],
                    'points': user_data['points'],
                    'school': user_data['school'],
                    'email': f"{user_data['username']}@example.com",
                    'birthday': date.today() - timedelta(days=365 * (user_data['grade'] + 6)),
                    'profile_completion': random.randint(60, 100)
                }
            )
            
            # Add random subjects
            num_subjects = random.randint(2, 4)
            random_subjects = random.sample(all_subjects, num_subjects)
            learner.subjects.set(random_subjects)
            
            self.stdout.write(self.style.SUCCESS(f'Created/updated user: {user.username}'))
        
        self.stdout.write(self.style.SUCCESS(f'Created {len(sample_users)} sample learners!'))