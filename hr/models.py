from django.db import models

class Employee(models.Model):
    employee_code = models.CharField(max_length=50, unique=True, verbose_name="社員番号")
    name = models.CharField(max_length=255, verbose_name="氏名")
    department = models.CharField(max_length=100, null=True, blank=True, verbose_name="部署")
    hire_date = models.DateField(null=True, blank=True, verbose_name="入社日")

    class Meta:
        verbose_name = "社員"
        verbose_name_plural = "社員"

    def __str__(self):
        return self.name

class Attendance(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, verbose_name="社員")
    date = models.DateField(verbose_name="日付")
    clock_in = models.TimeField(null=True, blank=True, verbose_name="出勤時間")
    clock_out = models.TimeField(null=True, blank=True, verbose_name="退勤時間")

    class Meta:
        verbose_name = "勤怠記録"
        verbose_name_plural = "勤怠記録"

    def __str__(self):
        return f"{self.employee.name} - {self.date}"
