# students/apps.py
from django.apps import AppConfig


class StudentsConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'students'
    verbose_name = "🎓 Студенттер менеджменті"

    def ready(self):
        """Django қосымшасы дайын болғанда шақырылады"""
        # Жай импорт жасау
        try:
            # Сигналдарды импорттау
            import students.signals  # noqa: F401
        except ImportError:
            # Егер signals.py жоқ болса, ештеңе жасама
            pass