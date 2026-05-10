from django.db import IntegrityError
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone

from .forms import AppUserForm, CourseForm, EnrollmentForm
from .models import AppUser, Course, Enrollment


def normalize_role(role: str | None) -> str:
    return "admin" if role == "admin" else "user"


def role_query(role: str) -> str:
    return f"?role={normalize_role(role)}"


def get_role(request) -> str:
    return normalize_role(request.GET.get("role"))


def base_context(request) -> dict:
    role = get_role(request)
    return {
        "role": role,
        "role_query": role_query(role),
    }


def admin_required(request) -> HttpResponse | None:
    if get_role(request) != "admin":
        return HttpResponse(
            """
            <html>
                <head><title>Доступ заборонено</title></head>
                <body>
                    <h1>Доступ заборонено</h1>
                    <p>Ця сторінка доступна тільки для адміністратора.</p>
                    <p><a href="/courses/?role=user">Назад до курсів</a></p>
                </body>
            </html>
            """,
            status=403,
        )
    return None


def redirect_with_role(route_name: str, role: str = "admin", *args) -> HttpResponse:
    return redirect(f"{reverse(route_name, args=args)}{role_query(role)}")


def render_not_found(request, object_name: str, object_id: int):
    context = base_context(request)
    context.update({"object_name": object_name, "object_id": object_id})
    return render(request, "courses/not_found.html", context, status=404)


def index(request):
    context = base_context(request)
    context.update(
        {
            "courses_count": Course.objects.count(),
            "users_count": AppUser.objects.count(),
            "enrollments_count": Enrollment.objects.count(),
        }
    )
    return render(request, "courses/index.html", context)


def course_list(request):
    context = base_context(request)
    context["courses"] = Course.objects.all()
    return render(request, "courses/courses.html", context)


def course_detail(request, course_id: int):
    course = Course.objects.filter(pk=course_id).first()
    if course is None:
        return render_not_found(request, "курс", course_id)

    context = base_context(request)
    context.update(
        {
            "course": course,
            "course_enrollments": Enrollment.objects.select_related("user", "course").filter(course=course),
            "current_user_enrolled": False,
        }
    )
    current_user = AppUser.objects.filter(role=AppUser.ROLE_USER).first()
    if current_user:
        context["current_user_enrolled"] = Enrollment.objects.filter(user=current_user, course=course).exists()
    return render(request, "courses/course_detail.html", context)


def course_create(request):
    denied = admin_required(request)
    if denied:
        return denied

    role = get_role(request)
    if request.method == "POST":
        form = CourseForm(request.POST)
        if form.is_valid():
            course = form.save()
            return redirect_with_role("courses:course_detail", role, course.id)
    else:
        form = CourseForm()

    context = base_context(request)
    context.update(
        {
            "form": form,
            "form_title": "Додати курс",
            "action_url": f"{reverse('courses:course_create')}{role_query(role)}",
        }
    )
    return render(request, "courses/course_form.html", context)


def course_update(request, course_id: int):
    denied = admin_required(request)
    if denied:
        return denied

    course = Course.objects.filter(pk=course_id).first()
    if course is None:
        return render_not_found(request, "курс", course_id)

    role = get_role(request)
    if request.method == "POST":
        form = CourseForm(request.POST, instance=course)
        if form.is_valid():
            course = form.save()
            return redirect_with_role("courses:course_detail", role, course.id)
    else:
        form = CourseForm(instance=course)

    context = base_context(request)
    context.update(
        {
            "form": form,
            "form_title": "Змінити курс",
            "action_url": f"{reverse('courses:course_update', args=[course.id])}{role_query(role)}",
        }
    )
    return render(request, "courses/course_form.html", context)


def course_delete(request, course_id: int):
    denied = admin_required(request)
    if denied:
        return denied

    course = Course.objects.filter(pk=course_id).first()
    if course is None:
        return render_not_found(request, "курс", course_id)
    if request.method == "POST":
        course.delete()
    return redirect_with_role("courses:course_list", get_role(request))


def user_list(request):
    context = base_context(request)
    context["users"] = AppUser.objects.all()
    return render(request, "courses/users.html", context)


def user_create(request):
    denied = admin_required(request)
    if denied:
        return denied

    role = get_role(request)
    if request.method == "POST":
        form = AppUserForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect_with_role("courses:user_list", role)
    else:
        form = AppUserForm()

    context = base_context(request)
    context.update(
        {
            "form": form,
            "form_title": "Додати користувача",
            "action_url": f"{reverse('courses:user_create')}{role_query(role)}",
        }
    )
    return render(request, "courses/user_form.html", context)


def user_update(request, user_id: int):
    denied = admin_required(request)
    if denied:
        return denied

    user = AppUser.objects.filter(pk=user_id).first()
    if user is None:
        return render_not_found(request, "користувача", user_id)

    role = get_role(request)
    if request.method == "POST":
        form = AppUserForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            return redirect_with_role("courses:user_list", role)
    else:
        form = AppUserForm(instance=user)

    context = base_context(request)
    context.update(
        {
            "form": form,
            "form_title": "Змінити користувача",
            "action_url": f"{reverse('courses:user_update', args=[user.id])}{role_query(role)}",
        }
    )
    return render(request, "courses/user_form.html", context)


def user_delete(request, user_id: int):
    denied = admin_required(request)
    if denied:
        return denied

    user = AppUser.objects.filter(pk=user_id).first()
    if user is None:
        return render_not_found(request, "користувача", user_id)
    if request.method == "POST":
        user.delete()
    return redirect_with_role("courses:user_list", get_role(request))


def enrollment_list(request):
    context = base_context(request)
    context["enrollments"] = Enrollment.objects.select_related("user", "course")
    return render(request, "courses/enrollments.html", context)


def enrollment_create(request):
    denied = admin_required(request)
    if denied:
        return denied

    role = get_role(request)
    if request.method == "POST":
        form = EnrollmentForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect_with_role("courses:enrollment_list", role)
    else:
        form = EnrollmentForm()

    context = base_context(request)
    context.update(
        {
            "form": form,
            "form_title": "Додати запис",
            "action_url": f"{reverse('courses:enrollment_create')}{role_query(role)}",
        }
    )
    return render(request, "courses/enrollment_form.html", context)


def enrollment_update(request, enrollment_id: int):
    denied = admin_required(request)
    if denied:
        return denied

    enrollment = Enrollment.objects.filter(pk=enrollment_id).first()
    if enrollment is None:
        return render_not_found(request, "запис", enrollment_id)

    role = get_role(request)
    if request.method == "POST":
        form = EnrollmentForm(request.POST, instance=enrollment)
        if form.is_valid():
            form.save()
            return redirect_with_role("courses:enrollment_list", role)
    else:
        form = EnrollmentForm(instance=enrollment)

    context = base_context(request)
    context.update(
        {
            "form": form,
            "form_title": "Змінити запис",
            "action_url": f"{reverse('courses:enrollment_update', args=[enrollment.id])}{role_query(role)}",
        }
    )
    return render(request, "courses/enrollment_form.html", context)


def enrollment_delete(request, enrollment_id: int):
    denied = admin_required(request)
    if denied:
        return denied

    enrollment = Enrollment.objects.filter(pk=enrollment_id).first()
    if enrollment is None:
        return render_not_found(request, "запис", enrollment_id)
    if request.method == "POST":
        enrollment.delete()
    return redirect_with_role("courses:enrollment_list", get_role(request))


def enroll_in_course(request, course_id: int):
    if request.method != "POST":
        return redirect_with_role("courses:course_detail", get_role(request), course_id)

    course = Course.objects.filter(pk=course_id).first()
    if course is None:
        return render_not_found(request, "курс", course_id)

    user = AppUser.objects.filter(role=AppUser.ROLE_USER).first()
    if user is None:
        return HttpResponse("Немає звичайного користувача для запису на курс.", status=400)

    try:
        Enrollment.objects.get_or_create(
            user=user,
            course=course,
            defaults={"enrolled_at": timezone.now()},
        )
    except IntegrityError:
        pass
    return redirect_with_role("courses:course_detail", "user", course.id)


def about(request):
    return render(request, "courses/about.html", base_context(request))


def search(request):
    query = request.GET.get("q", "").strip()
    courses = Course.objects.none()
    if query:
        courses = Course.objects.filter(Q(title__icontains=query) | Q(description__icontains=query))

    context = base_context(request)
    context.update(
        {
            "courses": courses,
            "search_query": query,
            "is_search": True,
        }
    )
    return render(request, "courses/courses.html", context)
