from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import SystemSettings

@admin.register(SystemSettings)
class SystemSettingsAdmin(ModelAdmin):
    # シングルトンのための制御（追加は1つのみ、削除は禁止）
    def has_add_permission(self, request):
        return not SystemSettings.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    fieldsets = (
        ("基本・システムコア設定 (元.env)", {
            "fields": (
                "site_name",
                ("debug_mode", "secret_key"),
                "database_url",
            ),
        }),
        ("メール送信 (SMTP) 設定", {
            "classes": ("tab",),
            "fields": (
                "email_host",
                "email_port",
                "email_use_tls",
                "email_host_user",
                "email_host_password",
                "default_from_email",
            ),
        }),
        ("AI (Gemini) 設定", {
            "classes": ("tab",),
            "fields": (
                "gemini_api_key",
            ),
        }),
        ("Supabase 連携設定", {
            "classes": ("tab",),
            "fields": (
                "supabase_url",
                "supabase_key",
                "supabase_storage_bucket",
            ),
        }),
        ("Google OAuth (Googleログイン) 設定", {
            "classes": ("tab",),
            "fields": (
                "google_oauth_client_id",
                "google_oauth_client_secret",
            ),
        }),
    )
