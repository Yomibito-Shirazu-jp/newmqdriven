from django.db import models
from django.conf import settings

class AILimit(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.CASCADE, verbose_name="ユーザー")
    feature = models.CharField(max_length=100, verbose_name="機能名")
    daily_count_limit = models.IntegerField(default=20, verbose_name="1日あたりの上限回数")
    monthly_yen_limit = models.IntegerField(default=3000, verbose_name="月額上限(円)")
    enabled = models.BooleanField(default=True, verbose_name="有効化")

    class Meta:
        verbose_name = "AI利用制限"
        verbose_name_plural = "AI利用制限"

    def __str__(self):
        return f"{self.user.username if self.user else 'Global'} - {self.feature}"

class AIUsageLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, verbose_name="ユーザー")
    feature = models.CharField(max_length=100, verbose_name="機能名")
    model = models.CharField(max_length=100, verbose_name="モデル名")
    input_chars = models.IntegerField(default=0, verbose_name="入力文字数")
    output_chars = models.IntegerField(default=0, verbose_name="出力文字数")
    estimated_cost_yen = models.DecimalField(max_digits=10, decimal_places=2, default=0, verbose_name="推定コスト(円)")
    status = models.CharField(max_length=30, verbose_name="ステータス")
    error_message = models.TextField(blank=True, verbose_name="エラーメッセージ")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="作成日時")

    class Meta:
        verbose_name = "AI利用ログ"
        verbose_name_plural = "AI利用ログ"

    def __str__(self):
        return f"{self.user} - {self.feature} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"
