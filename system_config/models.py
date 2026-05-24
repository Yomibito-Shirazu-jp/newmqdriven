from django.db import models

class SystemSettings(models.Model):
    # シングルトン（1レコードのみ）
    site_name = models.CharField(max_length=255, default="文唱堂印刷 ERP", verbose_name="サイト名")
    
    # 基本セキュリティ・デバッグ（元.env項目）
    debug_mode = models.BooleanField(default=True, verbose_name="デバッグモード (DEBUG)")
    secret_key = models.CharField(
        max_length=255, 
        default="django-insecure-&pm&l5v2t5@taamk&-p41ti@)$srj%ps!v7lz+u=v*h47*bo91", 
        verbose_name="シークレットキー (SECRET_KEY)"
    )
    
    # データベース設定（元.env項目）
    database_url = models.CharField(
        max_length=500, 
        default="sqlite:///db.sqlite3", 
        verbose_name="データベース接続URL (DATABASE_URL)",
        help_text="本番のSupabase等に繋ぐ場合は、postgresql://... のURLを入力してください。"
    )

    # SMTP設定（元.env項目）
    email_host = models.CharField(max_length=255, default="smtp.gmail.com", verbose_name="SMTPホスト")
    email_port = models.IntegerField(default=587, verbose_name="ポート番号")
    email_use_tls = models.BooleanField(default=True, verbose_name="TLS使用")
    email_host_user = models.CharField(max_length=255, blank=True, verbose_name="SMTPユーザー")
    email_host_password = models.CharField(max_length=255, blank=True, verbose_name="SMTPパスワード")
    default_from_email = models.CharField(max_length=255, default="noreply@example.com", verbose_name="送信元メールアドレス")
    
    # API設定（元.env項目）
    gemini_api_key = models.CharField(max_length=255, blank=True, verbose_name="Gemini APIキー")
    
    # Supabase設定（元.env項目）
    supabase_url = models.CharField(max_length=255, blank=True, verbose_name="Supabase URL")
    supabase_key = models.CharField(max_length=255, blank=True, verbose_name="Supabase キー")
    supabase_storage_bucket = models.CharField(max_length=255, default="erp-media", verbose_name="Supabase ストレージバケット名")

    # Google OAuth2 設定（Googleログイン用）
    google_oauth_client_id = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="Google OAuth クライアントID",
        help_text="Google Cloud Console > APIとサービス > 認証情報 で発行したOAuth 2.0 クライアントIDを入力してください。",
    )
    google_oauth_client_secret = models.CharField(
        max_length=255,
        blank=True,
        verbose_name="Google OAuth クライアントシークレット",
        help_text="同じくGoogle Cloud Consoleで発行したクライアントシークレットを入力してください。",
    )

    class Meta:
        verbose_name = "システム全体設定"
        verbose_name_plural = "システム全体設定"

    def __str__(self):
        return "システム設定"

    def save(self, *args, **kwargs):
        # 1レコードのみであることを保証
        self.pk = 1
        super(SystemSettings, self).save(*args, **kwargs)

    @classmethod
    def load(cls):
        obj, created = cls.objects.get_or_create(pk=1)
        return obj
