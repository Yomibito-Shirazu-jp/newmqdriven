from django.db import models
from django.contrib.auth.models import AbstractUser

class Department(models.Model):
    name = models.CharField(max_length=100, verbose_name="部署名")
    code = models.CharField(max_length=50, unique=True, verbose_name="部署コード")
    description = models.TextField(null=True, blank=True, verbose_name="説明")

    class Meta:
        verbose_name = "部署"
        verbose_name_plural = "部署"

    def __str__(self):
        return self.name

class Role(models.Model):
    name = models.CharField(max_length=100, verbose_name="ロール名")
    permissions_description = models.TextField(null=True, blank=True, verbose_name="権限説明")

    class Meta:
        verbose_name = "ロール"
        verbose_name_plural = "ロール"

    def __str__(self):
        return self.name

class User(AbstractUser):
    # 基本情報
    employee_id = models.CharField(max_length=50, unique=True, null=True, blank=True, verbose_name="社員番号")
    department = models.ForeignKey(Department, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="部署")
    role_type = models.ForeignKey(Role, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="役割")
    
    # AIが決定した入力項目
    birthday = models.DateField(null=True, blank=True, verbose_name="生年月日")
    blood_type_choices = [('A', 'A型'), ('B', 'B型'), ('O', 'O型'), ('AB', 'AB型')]
    blood_type = models.CharField(max_length=2, choices=blood_type_choices, blank=True, verbose_name="血液型")
    joined_date = models.DateField(null=True, blank=True, verbose_name="入社日")
    
    # AI分析・インサイト
    ai_profile_summary = models.TextField(null=True, blank=True, verbose_name="AI強み分析要約")
    ai_competency_tags = models.JSONField(default=list, blank=True, verbose_name="AI認定スキルタグ")
    ai_performance_score = models.IntegerField(default=0, verbose_name="期待値スコア")
    
    # 連絡先・その他
    phone_number = models.CharField(max_length=20, blank=True, verbose_name="緊急連絡先")
    is_external = models.BooleanField(default=False, verbose_name="外部/パートナー")

    class Meta:
        verbose_name = "ユーザー"
        verbose_name_plural = "ユーザー"

class Company(models.Model):
    name = models.CharField(max_length=255, verbose_name="会社名")
    address = models.TextField(verbose_name="住所")
    logo = models.ImageField(upload_to="company_logos/", null=True, blank=True, verbose_name="ロゴ")
    website = models.URLField(blank=True, verbose_name="ウェブサイト")

    class Meta:
        verbose_name = "会社情報"
        verbose_name_plural = "会社情報"

    def __str__(self):
        return self.name
