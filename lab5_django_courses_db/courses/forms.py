from django import forms

from .models import AppUser, Course, Enrollment


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ["title", "description", "teacher", "hours", "level", "tags"]
        labels = {
            "title": "Назва",
            "description": "Опис",
            "teacher": "Викладач",
            "hours": "Години",
            "level": "Рівень",
            "tags": "Теги",
        }
        widgets = {
            "description": forms.Textarea(attrs={"rows": 5}),
        }

    def clean_title(self):
        title = self.cleaned_data["title"].strip()
        if not title:
            raise forms.ValidationError("Назва курсу не може бути порожньою.")
        return title

    def clean_hours(self):
        hours = self.cleaned_data["hours"]
        if hours < 1 or hours > 300:
            raise forms.ValidationError("Кількість годин має бути від 1 до 300.")
        return hours

    def clean_level(self):
        level = self.cleaned_data["level"]
        allowed_levels = [value for value, _label in Course.LEVEL_CHOICES]
        if level not in allowed_levels:
            raise forms.ValidationError("Оберіть правильний рівень курсу.")
        return level

    def clean_tags(self):
        tags = self.cleaned_data["tags"].strip()
        return ", ".join(tag.strip().lower() for tag in tags.split(",") if tag.strip())


class AppUserForm(forms.ModelForm):
    class Meta:
        model = AppUser
        fields = ["username", "full_name", "role"]
        labels = {
            "username": "Логін",
            "full_name": "Ім'я",
            "role": "Роль",
        }

    def clean_username(self):
        username = self.cleaned_data["username"].strip()
        if not username:
            raise forms.ValidationError("Логін не може бути порожнім.")
        return username

    def clean_role(self):
        role = self.cleaned_data["role"]
        allowed_roles = [value for value, _label in AppUser.ROLE_CHOICES]
        if role not in allowed_roles:
            raise forms.ValidationError("Оберіть правильну роль.")
        return role


class EnrollmentForm(forms.ModelForm):
    class Meta:
        model = Enrollment
        fields = ["user", "course", "enrolled_at"]
        labels = {
            "user": "Користувач",
            "course": "Курс",
            "enrolled_at": "Дата запису",
        }
        widgets = {
            "enrolled_at": forms.DateTimeInput(attrs={"type": "datetime-local"}, format="%Y-%m-%dT%H:%M"),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["enrolled_at"].input_formats = ["%Y-%m-%dT%H:%M"]

    def clean(self):
        cleaned_data = super().clean()
        user = cleaned_data.get("user")
        course = cleaned_data.get("course")
        if user and course:
            duplicate = Enrollment.objects.filter(user=user, course=course)
            if self.instance.pk:
                duplicate = duplicate.exclude(pk=self.instance.pk)
            if duplicate.exists():
                raise forms.ValidationError("Такий запис користувача на курс уже існує.")
        return cleaned_data
