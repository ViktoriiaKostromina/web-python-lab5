from django.contrib import admin

from .models import AppUser, Course, Enrollment


admin.site.register(AppUser)
admin.site.register(Course)
admin.site.register(Enrollment)
