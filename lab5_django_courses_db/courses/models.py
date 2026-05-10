from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models


class AppUser(models.Model):
    ROLE_ADMIN = "admin"
    ROLE_USER = "user"
    ROLE_CHOICES = [
        (ROLE_ADMIN, "admin"),
        (ROLE_USER, "user"),
    ]

    username = models.CharField(max_length=50, unique=True)
    full_name = models.CharField(max_length=100)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=ROLE_USER)

    class Meta:
        ordering = ["id"]

    def __str__(self) -> str:
        return f"{self.full_name} ({self.username})"


class Course(models.Model):
    LEVEL_BEGINNER = "beginner"
    LEVEL_MIDDLE = "middle"
    LEVEL_ADVANCED = "advanced"
    LEVEL_CHOICES = [
        (LEVEL_BEGINNER, "beginner"),
        (LEVEL_MIDDLE, "middle"),
        (LEVEL_ADVANCED, "advanced"),
    ]

    title = models.CharField(max_length=150)
    description = models.TextField()
    teacher = models.CharField(max_length=100)
    hours = models.PositiveIntegerField(validators=[MinValueValidator(1), MaxValueValidator(300)])
    level = models.CharField(max_length=20, choices=LEVEL_CHOICES, default=LEVEL_BEGINNER)
    tags = models.CharField(max_length=200, help_text="Теги через кому")

    class Meta:
        ordering = ["id"]

    def __str__(self) -> str:
        return self.title

    def tag_list(self) -> list[str]:
        return [tag.strip() for tag in self.tags.split(",") if tag.strip()]


class Enrollment(models.Model):
    user = models.ForeignKey(AppUser, on_delete=models.CASCADE, related_name="enrollments")
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name="enrollments")
    enrolled_at = models.DateTimeField()

    class Meta:
        ordering = ["id"]
        constraints = [
            models.UniqueConstraint(fields=["user", "course"], name="unique_user_course_enrollment")
        ]

    def __str__(self) -> str:
        return f"{self.user.full_name} - {self.course.title}"
