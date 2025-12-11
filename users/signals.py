from django.db.models.signals import pre_save, post_save, m2m_changed
from django.dispatch import receiver
from django.db import transaction
from .models import Learner
from django.contrib.auth.models import User

FIELDS_WEIGHTS = {
    'email': 25,
    'grade': 20,
    'school': 15,
    'avatar': 10,
    'birthday': 10,
    'subjects': 20 
}

@receiver(pre_save, sender=Learner)
def store_old_instance(sender, instance, **kwargs):
    if instance.pk:
        try:
            instance._old_instance = Learner.objects.get(pk=instance.pk)
        except Learner.DoesNotExist:
            instance._old_instance = None
    else:
        instance._old_instance = None

@receiver(post_save, sender=Learner)
def award_points_all_fields(sender, instance, created, **kwargs):
    if created or not hasattr(instance, "_old_instance") or instance._old_instance is None:
        return

    old = instance._old_instance
    total_points = 0

    for field, weight in FIELDS_WEIGHTS.items():
        if field == 'subjects':
            old_subjects = set(old.subjects.all())
            new_subjects = set(instance.subjects.all())
            if new_subjects != old_subjects:
                total_points += weight
        else:
            old_value = getattr(old, field)
            new_value = getattr(instance, field)
            if new_value and old_value != new_value:
                total_points += weight

    if total_points > 0:
        transaction.on_commit(lambda: instance.add_points(total_points, reason="Profile fields updated"))


@receiver(post_save, sender=User)
def create_or_update_learner(sender, instance, created, **kwargs):
    if created:
        Learner.objects.create(user=instance)
    else:
        Learner.objects.get_or_create(user=instance)

@receiver(post_save, sender=Learner)
def update_profile_completion_on_save(sender, instance, **kwargs):
    def update_completion():
        try:
            refreshed_instance = Learner.objects.get(pk=instance.pk)
            refreshed_instance.update_profile_completion()
        except Learner.DoesNotExist:
            pass
    
    transaction.on_commit(update_completion)


@receiver(m2m_changed, sender=Learner.subjects.through)
def update_profile_completion_on_subjects_change(sender, instance, action, **kwargs):
    if action in ['post_add', 'post_remove', 'post_clear']:
        def update_completion():
            try:
                refreshed_instance = Learner.objects.get(pk=instance.pk)
                refreshed_instance.update_profile_completion()
            except Learner.DoesNotExist:
                pass
        
        transaction.on_commit(update_completion)
        


            
