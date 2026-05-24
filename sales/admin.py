from django.contrib import admin
from django.utils.html import format_html
from unfold.admin import ModelAdmin, TabularInline
from .models import Lead, Project, Estimate, EstimateItem, Job

class EstimateItemInline(TabularInline):
    model = EstimateItem
    extra = 1
    tab = True # Unfold specific: show in a separate tab

@admin.register(Lead)
class LeadAdmin(ModelAdmin):
    list_display = ("lead_card", "status_label", "score_gauge", "probability_bar", "assigned_info")
    list_filter = ("status", "source")
    
    # 詳細画面のレイアウト
    fieldsets = (
        ("リード基本情報", {
            "fields": (
                ("name", "company"),
                ("email", "phone"),
                ("status", "assigned_to"),
            ),
        }),
        ("商談・スコアリング", {
            "classes": ("tab",),
            "fields": (
                ("lead_score", "conversion_probability"),
                ("estimated_value", "actual_value"),
                "expected_close_date",
            ),
        }),
        ("マーケティング情報", {
            "classes": ("tab",),
            "fields": (
                "source",
                ("utm_campaign", "utm_source", "utm_medium"),
            ),
        }),
        ("AI分析 & 備考", {
            "classes": ("tab",),
            "fields": (
                "ai_investigation",
                "ai_draft_proposal",
                "notes",
            ),
        }),
    )

    @admin.display(description="リード情報")
    def lead_card(self, obj):
        return format_html('<div class="font-bold text-slate-800">{}</div><div class="text-[10px] text-slate-400">{}</div>', obj.name or "?", obj.company or "-")

    @admin.display(description="ステータス")
    def status_label(self, obj):
        colors = {'未対応': 'bg-slate-100 text-slate-600', '対応中': 'bg-blue-100 text-blue-700', '成約': 'bg-green-100 text-green-700'}
        cls = colors.get(obj.status, 'bg-gray-100 text-gray-600')
        return format_html('<span class="px-2 py-1 rounded-md text-[10px] font-bold {}">{}</span>', cls, obj.status)

    @admin.display(description="スコア")
    def score_gauge(self, obj):
        color = "text-red-500" if (obj.lead_score or 0) < 30 else "text-amber-500" if (obj.lead_score or 0) < 70 else "text-green-500"
        return format_html('<span class="font-black text-lg {}">{}</span>', color, obj.lead_score)

    @admin.display(description="成約確率")
    def probability_bar(self, obj):
        val = obj.conversion_probability or 0
        return format_html('<div class="w-16 h-1 bg-slate-100 rounded-full overflow-hidden"><div class="h-full bg-blue-500" style="width: {}%"></div></div>', val)

    @admin.display(description="担当")
    def assigned_info(self, obj):
        return obj.assigned_to.username if obj.assigned_to else "-"

@admin.register(Project)
class ProjectAdmin(ModelAdmin):
    list_display = ("project_title", "customer", "status_indicator", "revenue_mq")
    list_filter = ("status",)
    
    fieldsets = (
        ("プロジェクト基本情報", {
            "fields": (
                ("project_code", "project_name"),
                ("customer", "sales_user"),
                ("status", "delivery_date"),
            ),
        }),
        ("収支状況(MQ分析)", {
            "fields": (
                ("amount", "total_cost"),
            ),
        }),
    )

    @admin.display(description="プロジェクト")
    def project_title(self, obj):
        return format_html('<b>{}</b><br><span class="text-[10px] font-mono text-slate-400">{}</span>', obj.project_name, obj.project_code)

    @admin.display(description="進捗")
    def status_indicator(self, obj):
        return format_html('<div class="flex items-center gap-1.5"><span class="size-2 rounded-full bg-blue-500"></span><span class="text-xs font-medium">{}</span></div>', obj.status)

    @admin.display(description="売上 / 粗利")
    def revenue_mq(self, obj):
        return format_html('<div class="text-right font-mono text-xs">¥{}</div>', f"{obj.amount:,}")

@admin.register(Estimate)
class EstimateAdmin(ModelAdmin):
    list_display = ("estimate_no", "title_display", "total_badge", "mq_analysis_view")
    inlines = [EstimateItemInline]
    
    fieldsets = (
        ("見積基本情報", {
            "fields": (
                ("estimate_number", "project"),
                ("title", "pattern_name"),
                "status",
            ),
        }),
        ("納品・支払条件", {
            "classes": ("tab",),
            "fields": (
                ("valid_until", "delivery_place"),
                "transaction_method",
                "specification",
            ),
        }),
        ("MQ分析・金額", {
            "classes": ("tab",),
            "fields": (
                ("subtotal", "consumption_tax", "total"),
                ("variable_cost", "mq_amount", "mq_rate"),
                "note",
            ),
        }),
    )

    @admin.display(description="見積番号")
    def estimate_no(self, obj):
        return format_html('<span class="font-mono font-bold text-slate-500">{}</span>', obj.estimate_number)

    @admin.display(description="件名")
    def title_display(self, obj):
        return format_html('<div class="font-medium text-slate-900">{}</div>', obj.title)

    @admin.display(description="税込合計")
    def total_badge(self, obj):
        return format_html('<div class="px-2 py-1 bg-slate-900 text-white rounded text-xs font-bold">¥{}</div>', f"{obj.total:,}")

    @admin.display(description="MQ分析")
    def mq_analysis_view(self, obj):
        return format_html('<div class="text-xs font-bold text-green-600">{}% / ¥{}</div>', obj.mq_rate, f"{obj.mq_amount:,}")

@admin.register(Job)
class JobAdmin(ModelAdmin):
    list_display = ("job_number", "title", "status", "due_date")
    fieldsets = (
        ("ジョブ基本情報", {
            "fields": (
                ("job_number", "project"),
                "title",
                ("status", "due_date", "quantity"),
            ),
        }),
        ("印刷仕様", {
            "fields": (
                ("paper_type", "finishing"),
                "details",
            ),
        }),
    )
