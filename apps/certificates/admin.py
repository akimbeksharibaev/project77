from django.contrib import admin
from .models import Subject, Group, Certificate


@admin.register(Subject)
class SubjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'color_code')
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Group)
class GroupAdmin(admin.ModelAdmin):
    list_display = ('name', 'level', 'total_students', 'teacher_name')
    list_filter = ('level',)


@admin.register(Certificate)
class CertificateAdmin(admin.ModelAdmin):
    list_display = ('get_full_name', 'subject', 'group', 'score_ball', 'earned_month', 'is_active')
    list_filter = ('subject', 'level', 'is_active')
    search_fields = ('student_first_name', 'student_last_name')

    def get_full_name(self, obj):
        return obj.get_full_name()
