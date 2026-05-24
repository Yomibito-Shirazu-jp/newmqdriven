from django.db import models
from django.conf import settings

class ApplicationCode(models.Model):
    code = models.CharField(max_length=50, unique=True, verbose_name="申請種別コード")
    name = models.CharField(max_length=100, verbose_name="申請種別名")
    description = models.TextField(null=True, blank=True, verbose_name="説明")
    is_active = models.BooleanField(default=True, verbose_name="有効")

    class Meta:
        verbose_name = "申請種別マスター"
        verbose_name_plural = "申請種別マスター"

    def __str__(self):
        return self.name

class ApprovalRoute(models.Model):
    name = models.CharField(max_length=100, verbose_name="ルート名")
    route_data = models.JSONField(null=True, blank=True, verbose_name="ルート設定(JSON)")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="作成日時")

    class Meta:
        verbose_name = "承認ルート"
        verbose_name_plural = "承認ルート"

    def __str__(self):
        return self.name

class Application(models.Model):
    STATUS_CHOICES = [
        ('draft', '下書き'),
        ('pending_approval', '承認待ち'),
        ('approved', '承認済'),
        ('rejected', '却下'),
        ('cancelled', '取消'),
    ]
    
    ACCOUNTING_STATUS_CHOICES = [
        ('none', '未生成'),
        ('draft', '仕訳下書き'),
        ('posted', '仕訳確定'),
    ]

    applicant = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='applications', verbose_name="申請者")
    application_code = models.ForeignKey(ApplicationCode, on_delete=models.PROTECT, verbose_name="申請種別")
    status = models.CharField(max_length=30, choices=STATUS_CHOICES, default='draft', verbose_name="ステータス")
    accounting_status = models.CharField(max_length=30, choices=ACCOUNTING_STATUS_CHOICES, default='none', verbose_name="会計ステータス")
    handling_status = models.CharField(max_length=50, null=True, blank=True, verbose_name="処理ステータス")
    
    form_data = models.JSONField(null=True, blank=True, verbose_name="申請データ")
    document_url = models.URLField(null=True, blank=True, verbose_name="関連ドキュメントURL")
    
    # タイムスタンプ
    submitted_at = models.DateTimeField(null=True, blank=True, verbose_name="提出日時")
    approved_at = models.DateTimeField(null=True, blank=True, verbose_name="最終承認日時")
    rejected_at = models.DateTimeField(null=True, blank=True, verbose_name="却下日時")
    last_reminded_at = models.DateTimeField(null=True, blank=True, verbose_name="最終督促日時")
    
    # 承認フロー制御
    current_level = models.IntegerField(default=1, verbose_name="現在のステップ")
    approver = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='pending_approvals', verbose_name="現在の承認担当者")
    approval_route = models.ForeignKey(ApprovalRoute, on_delete=models.PROTECT, verbose_name="承認ルート")
    rejection_reason = models.TextField(null=True, blank=True, verbose_name="却下理由")
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="作成日時")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新日時")

    class Meta:
        verbose_name = "申請"
        verbose_name_plural = "申請"

    def __str__(self):
        return f"{self.application_code.name} - {self.applicant.username} ({self.get_status_display()})"
