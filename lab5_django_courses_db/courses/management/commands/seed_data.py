from datetime import datetime

from django.core.management.base import BaseCommand
from django.utils import timezone

from courses.models import AppUser, Course, Enrollment


class Command(BaseCommand):
    help = "Create initial data for Laboratory Work 5."

    def handle(self, *args, **options):
        if AppUser.objects.exists() or Course.objects.exists():
            self.stdout.write(self.style.WARNING("Initial data already exists."))
            return

        admin = AppUser.objects.create(username="admin", full_name="Адміністратор", role=AppUser.ROLE_ADMIN)
        student = AppUser.objects.create(username="student", full_name="Вікторія Костроміна", role=AppUser.ROLE_USER)
        guest = AppUser.objects.create(username="guest", full_name="Олег Мельник", role=AppUser.ROLE_USER)

        python_course = Course.objects.create(
            title="Основи Python",
            description="Базові конструкції мови Python, функції, списки та прості програми.",
            teacher="Іван Петренко",
            hours=36,
            level=Course.LEVEL_BEGINNER,
            tags="python, programming, basics",
        )
        django_course = Course.objects.create(
            title="Веброзробка з Django",
            description="Маршрутизація, представлення, форми, моделі та шаблони у Django.",
            teacher="Олена Шевченко",
            hours=42,
            level=Course.LEVEL_MIDDLE,
            tags="django, web, forms",
        )
        html_course = Course.objects.create(
            title="HTML та CSS",
            description="Структура HTML-сторінок, стилізація, таблиці, картки та навігація.",
            teacher="Андрій Коваленко",
            hours=28,
            level=Course.LEVEL_BEGINNER,
            tags="html, css, frontend",
        )
        web_course = Course.objects.create(
            title="Основи вебзастосунків",
            description="HTTP-запити, відповіді, URL-маршрути та серверні шаблони.",
            teacher="Наталія Бондар",
            hours=32,
            level=Course.LEVEL_BEGINNER,
            tags="web, http, routing",
        )

        enrolled_at = timezone.make_aware(datetime(2026, 1, 10, 9, 0))
        Enrollment.objects.create(user=student, course=python_course, enrolled_at=enrolled_at)
        Enrollment.objects.create(user=student, course=django_course, enrolled_at=enrolled_at)
        Enrollment.objects.create(user=guest, course=html_course, enrolled_at=enrolled_at)
        Enrollment.objects.create(user=admin, course=web_course, enrolled_at=enrolled_at)

        self.stdout.write(self.style.SUCCESS("Initial data created successfully."))
