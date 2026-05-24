from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import Employee, Attendance

@admin.register(Employee)
class EmployeeAdmin(ModelAdmin):
    list_display = ('employee_code', 'name', 'department', 'hire_date')
    search_fields = ('employee_code', 'name')

@admin.register(Attendance)
class AttendanceAdmin(ModelAdmin):
    list_display = ('employee', 'date', 'clock_in', 'clock_out')
    list_filter = ('date', 'employee')
