from django.urls import path

from . import views


app_name = "courses"

urlpatterns = [
    path("", views.index, name="index"),
    path("courses/", views.course_list, name="course_list"),
    path("courses/<int:course_id>/", views.course_detail, name="course_detail"),
    path("courses/<int:course_id>/enroll/", views.enroll_in_course, name="enroll_in_course"),
    path("users/", views.user_list, name="user_list"),
    path("enrollments/", views.enrollment_list, name="enrollment_list"),
    path("about/", views.about, name="about"),
    path("search/", views.search, name="search"),
    path("admin/courses/new/", views.course_create, name="course_create"),
    path("admin/courses/<int:course_id>/edit/", views.course_update, name="course_update"),
    path("admin/courses/<int:course_id>/delete/", views.course_delete, name="course_delete"),
    path("admin/users/new/", views.user_create, name="user_create"),
    path("admin/users/<int:user_id>/edit/", views.user_update, name="user_update"),
    path("admin/users/<int:user_id>/delete/", views.user_delete, name="user_delete"),
    path("admin/enrollments/new/", views.enrollment_create, name="enrollment_create"),
    path("admin/enrollments/<int:enrollment_id>/edit/", views.enrollment_update, name="enrollment_update"),
    path("admin/enrollments/<int:enrollment_id>/delete/", views.enrollment_delete, name="enrollment_delete"),
]
