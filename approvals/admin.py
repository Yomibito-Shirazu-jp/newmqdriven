from django.contrib import admin, messages
from django.core.mail import send_mail
from django.utils import timezone
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from unfold.admin import ModelAdmin
from unfold.decorators import action
from .models import ApplicationCode, ApprovalRoute, Application

@admin.register(ApplicationCode)
class ApplicationCodeAdmin(ModelAdmin):
    list_display = ("code", "name", "status_toggle")
    search_fields = ("name", "code")

    @admin.display(description="状態")
    def status_toggle(self, obj):
        if obj.is_active:
            return mark_safe('<span class="text-xs text-green-600 bg-green-50 px-2 py-0.5 rounded-full font-bold">有効</span>')
        return mark_safe('<span class="text-xs text-slate-400 bg-slate-50 px-2 py-0.5 rounded-full">無効</span>')

@admin.register(ApprovalRoute)
class ApprovalRouteAdmin(ModelAdmin):
    list_display = ("name", "created_at_display")
    search_fields = ("name",)

    @admin.display(description="作成日時")
    def created_at_display(self, obj):
        return obj.created_at.strftime("%Y-%m-%d %H:%M") if obj.created_at else "-"

@admin.register(Application)
class ApplicationAdmin(ModelAdmin):
    list_display = ("id", "application_code", "applicant_info", "status_badge", "accounting_badge", "submitted_at_display")
    list_filter = ("status", "accounting_status", "application_code")
    search_fields = ("applicant__username", "rejection_reason")
    readonly_fields = ("submitted_at", "approved_at", "rejected_at", "created_at", "updated_at")
    
    fieldsets = (
        ("基本情報", {
            "fields": (
                ("applicant", "application_code"),
                ("status", "accounting_status", "handling_status"),
            )
        }),
        ("申請内容", {
            "classes": ("tab",),
            "fields": ("form_data", "document_url"),
        }),
        ("承認フロー制御", {
            "classes": ("tab",),
            "fields": ("approval_route", "current_level", "approver", "rejection_reason"),
        }),
        ("タイムスタンプ", {
            "classes": ("tab",),
            "fields": (
                ("submitted_at", "approved_at"),
                ("rejected_at", "last_reminded_at"),
            ),
        }),
    )

    @admin.display(description="申請者")
    def applicant_info(self, obj):
        return format_html('<b>{}</b>', obj.applicant.get_full_name() or obj.applicant.username)

    @admin.display(description="ステータス")
    def status_badge(self, obj):
        colors = {
            'draft': 'bg-slate-100 text-slate-800 border-slate-200',
            'pending_approval': 'bg-amber-100 text-amber-800 border-amber-200 animate-pulse',
            'approved': 'bg-green-100 text-green-800 border-green-200',
            'rejected': 'bg-red-100 text-red-800 border-red-200',
            'cancelled': 'bg-gray-100 text-gray-400 border-gray-200',
        }
        cls = colors.get(obj.status, 'bg-slate-100 text-slate-800 border-slate-200')
        return format_html('<span class="px-2 py-0.5 border rounded-md text-[10px] font-bold {}">{}</span>', cls, obj.get_status_display())

    @admin.display(description="会計連携")
    def accounting_badge(self, obj):
        colors = {
            'none': 'bg-slate-100 text-slate-400',
            'draft': 'bg-blue-50 text-blue-700 border-blue-200',
            'posted': 'bg-green-50 text-green-700 border-green-200',
        }
        cls = colors.get(obj.accounting_status, 'bg-slate-50 text-slate-400')
        return format_html('<span class="px-2 py-0.5 border rounded-md text-[10px] {}">{}</span>', cls, obj.get_accounting_status_display())

    @admin.display(description="提出日時")
    def submitted_at_display(self, obj):
        return obj.submitted_at.strftime("%Y-%m-%d %H:%M") if obj.submitted_at else "-"

    # --- ワークフロー自動化 (データアクション) ---

    @action(description="選択した申請を承認する", url_path="approve-bulk")
    def action_approve_bulk(self, request, queryset):
        count = 0
        # 'pending_approval' のもののみ処理する
        for app in queryset.filter(status='pending_approval'):
            app.status = 'approved'
            app.approved_at = timezone.now()
            app.save()
            
            # メール通知の送信
            try:
                send_mail(
                    "【承認通知】申請が承認されました",
                    f"あなたの申請（ID: {app.id}）が最終承認されました。\n確認はこちら: /admin/approvals/application/{app.id}/change/",
                    None,
                    [app.applicant.email],
                    fail_silently=True,
                )
            except:
                pass
            count += 1
        
        self.message_user(request, f"{count} 件の申請を承認しました。", messages.SUCCESS)

    @action(description="選択した申請を却下する", url_path="reject-bulk")
    def action_reject_bulk(self, request, queryset):
        # 'pending_approval' のもののみ却下可能にする
        updated = queryset.filter(status='pending_approval').update(
            status='rejected', 
            rejected_at=timezone.now()
        )
        self.message_user(request, f"{updated} 件の申請を却下しました。", messages.WARNING)
