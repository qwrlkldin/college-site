# students/signals.py
from django.db.models.signals import post_migrate
from django.dispatch import receiver
from django.contrib.auth.models import Group, Permission
from django.contrib.contenttypes.models import ContentType
from students.models import Student


@receiver(post_migrate)
def create_user_groups(sender, **kwargs):
    """Миграциядан кейін рөлдерді автоматты түрде жасау"""

    # Студент рөлі
    student_group, created = Group.objects.get_or_create(name='Студент')
    if created:
        print('✅ "Студент" рөлі жасалды')

    # Оқытушы рөлі
    teacher_group, created = Group.objects.get_or_create(name='Оқытушы')
    if created:
        print('✅ "Оқытушы" рөлі жасалды')

    # Администратор рөлі
    admin_group, created = Group.objects.get_or_create(name='Администратор')
    if created:
        print('✅ "Администратор" рөлі жасалды')