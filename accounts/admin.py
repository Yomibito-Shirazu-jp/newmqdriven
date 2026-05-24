from django.contrib import admin, messages
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.utils.html import format_html, format_html_join
from unfold.admin import ModelAdmin
from unfold.decorators import action
from .models import User, Department, Role, Company
from ai.services import analyze_user_profile
from supabase import create_client
from system_config.models import SystemSettings

@admin.register(User)
class UserAdmin(BaseUserAdmin, ModelAdmin):
    # 一覧表示のカスタマイズ
    list_display = (
        "display_header",
        "department",
        "role_type",
        "display_ai_score",
        "display_tags",
        "is_active",
    )
    list_filter = ("department", "role_type", "is_active", "is_external")
    
    # Unfold用のヘッダー表示
    def display_header(self, obj):
        return format_html(
            '<div class="flex items-center">'
            '<div class="flex flex-col">'
            '<span class="font-bold text-gray-900 dark:text-white">{}</span>'
            '<span class="text-xs text-gray-500">{}</span>'
            '</div></div>',
            obj.get_full_name() or obj.username,
            obj.email
        )
    display_header.short_description = "ユーザー情報"

    def display_ai_score(self, obj):
        color = "text-green-600" if obj.ai_performance_score > 70 else "text-blue-600"
        return format_html(
            '<span class="font-mono font-bold {}">{} pts</span>',
            color, obj.ai_performance_score
        )
    display_ai_score.short_description = "AIスコア"

    def display_tags(self, obj):
        tags = obj.ai_competency_tags or []
        if not tags:
            return "-"
        return format_html_join(
            "",
            '<span class="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-blue-100 text-blue-800 mr-1">{}</span>',
            ((tag,) for tag in tags[:3]),
        )
    display_tags.short_description = "AIスキルタグ"

    # 詳細画面のレイアウト（Fieldsets + Tabs）
    fieldsets = (
        ("基本情報", {
            "fields": (("username", "password"), ("first_name", "last_name"), "email", "is_external"),
        }),
        ("組織・所属", {
            "classes": ("tab",),
            "fields": ("employee_id", "department", "role_type", "phone_number"),
        }),
        ("AI分析・インサイト", {
            "classes": ("tab",),
            "fields": ("ai_performance_score", "ai_profile_summary", "ai_competency_tags"),
        }),
        ("権限・ステータス", {
            "classes": ("tab",),
            "fields": ("is_active", "is_staff", "is_superuser", "groups", "user_permissions"),
        }),
    )

    # --- データアクション (自動化) ---
    
    @action(description="AIで特性を分析する", url_path="analyze-ai")
    def action_analyze_ai(self, request, queryset):
        for user in queryset:
            result = analyze_user_profile(user)
            # 解析結果からスコアと要約を簡易抽出（本番ではパーサーを入れる）
            user.ai_profile_summary = result
            if "スコア:" in result:
                try:
                    score_str = result.split("スコア:")[1].strip().split()[0]
                    user.ai_performance_score = int(score_str)
                except:
                    pass
            user.save()
        
        self.message_user(request, f"{queryset.count()} 名の分析が完了しました。", messages.SUCCESS)

    @action(description="Supabaseに同期する", url_path="sync-supabase")
    def action_sync_supabase(self, request, queryset):
        config = SystemSettings.load()
        if not config.supabase_url or not config.supabase_key:
            self.message_user(request, "SupabaseのURLまたはキーが設定されていません。", messages.ERROR)
            return

        supabase = create_client(config.supabase_url, config.supabase_key)
        count = 0
        for user in queryset:
            data = {
                "id": str(user.id),
                "username": user.username,
                "email": user.email,
                "ai_score": user.ai_performance_score,
                "summary": user.ai_profile_summary
            }
            # profilesテーブルにupsert（なければ作成、あれば更新）
            try:
                supabase.table("profiles").upsert(data).execute()
                count += 1
            except Exception as e:
                self.message_user(request, f"同期中にエラーが発生しました: {str(e)}", messages.ERROR)
                break
        
        if count > 0:
            self.message_user(request, f"{count} 名をSupabaseに同期しました。", messages.SUCCESS)

@admin.register(Department)
class DepartmentAdmin(ModelAdmin):
    list_display = ("name", "code", "description")

@admin.register(Role)
class RoleAdmin(ModelAdmin):
    list_display = ("name", "permissions_description")

@admin.register(Company)
class CompanyAdmin(ModelAdmin):
    list_display = ("name", "address", "website")
