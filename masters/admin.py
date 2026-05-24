from django.contrib import admin
from django.utils.html import format_html
from django.utils.safestring import mark_safe
from unfold.admin import ModelAdmin
from .models import CustomerRank, Customer, Product, AccountItem

@admin.register(CustomerRank)
class CustomerRankAdmin(ModelAdmin):
    list_display = ("name_display", "default_markup_display")
    
    @admin.display(description="ランク")
    def name_display(self, obj):
        colors = {'S': 'bg-red-100 text-red-700', 'A': 'bg-amber-100 text-amber-700', 'B': 'bg-blue-100 text-blue-700'}
        color_class = colors.get(obj.id, 'bg-gray-100 text-gray-700')
        return format_html('<span class="px-3 py-1 rounded-full text-xs font-bold border {}">{}</span>', color_class, obj.name)

    @admin.display(description="標準マージン")
    def default_markup_display(self, obj):
        return f"{obj.default_markup}%" if obj.default_markup else "-"

@admin.register(Customer)
class CustomerAdmin(ModelAdmin):
    list_display = ("customer_info", "rank_badge", "payment_info", "contact_summary", "ai_status")
    list_filter = ("rank", "sales_type", "customer_division", "closing_day")
    search_fields = ("customer_name", "customer_code")
    list_display_links = ("customer_info",)
    
    # 編集画面（下層ページ）のレイアウト最適化
    fieldsets = (
        ("基本情報", {
            "fields": (
                ("customer_code", "customer_name"),
                ("rank", "sales_type", "customer_division"),
            ),
        }),
        ("連絡先・所在地", {
            "classes": ("tab",),
            "fields": (
                "post_code",
                "address",
                ("phone_number", "fax_number"),
                "email",
                "website_url",
            ),
        }),
        ("取引・支払条件", {
            "classes": ("tab",),
            "fields": (
                ("closing_day", "pay_day"),
                ("representative_name", "representative_title"),
                ("bank_name", "branch_name", "branch_code"),
                ("account_no", "account_name_kana"),
            ),
        }),
        ("システム・AI分析", {
            "classes": ("tab",),
            "fields": (
                "is_customer_chart",
                "ai_analysis",
                "note",
            ),
        }),
    )

    @admin.display(description="顧客情報")
    def customer_info(self, obj):
        return format_html('<div><div class="text-sm font-bold text-slate-900">{}</div><div class="text-xs text-slate-500 font-mono">#{}</div></div>', obj.customer_name, obj.customer_code or "---")

    @admin.display(description="ランク")
    def rank_badge(self, obj):
        if not obj.rank: return "-"
        return format_html('<span class="px-2 py-0.5 rounded text-[10px] font-black uppercase bg-slate-900 text-white">{}</span>', obj.rank.name)

    @admin.display(description="取引条件")
    def payment_info(self, obj):
        return format_html('<div class="text-xs text-slate-600">締: {} / 払: {}</div>', obj.closing_day or "-", obj.pay_day or "-")

    @admin.display(description="連絡先")
    def contact_summary(self, obj):
        return format_html('<div class="flex gap-2 text-slate-400">📞 {}</div>', obj.phone_number or "-")

    @admin.display(description="AI分析")
    def ai_status(self, obj):
        color = "bg-green-500 animate-pulse" if obj.ai_analysis else "bg-slate-200"
        return format_html('<span class="flex size-2 rounded-full {}"></span>', color)

@admin.register(Product)
class ProductAdmin(ModelAdmin):
    list_display = ("name_with_code", "category_badge", "price_display", "status_toggle")
    
    fieldsets = (
        ("商品基本情報", {
            "fields": (
                ("code", "name"),
                ("category", "standard_price"),
                "is_active",
            ),
        }),
        ("詳細説明", {
            "fields": ("description",),
        }),
    )

    @admin.display(description="商品")
    def name_with_code(self, obj):
        return format_html('<b>{}</b><br><small class="text-slate-400">{}</small>', obj.name, obj.code)

    @admin.display(description="カテゴリ")
    def category_badge(self, obj):
        if not obj.category: return "-"
        return format_html('<span class="text-[10px] border border-slate-200 px-1.5 py-0.5 rounded text-slate-500">{}</span>', obj.category)

    @admin.display(description="単価")
    def price_display(self, obj):
        return format_html('<span class="font-mono text-blue-600 font-bold">¥{}</span>', f"{(obj.standard_price or 0):,}")

    @admin.display(description="状態")
    def status_toggle(self, obj):
        if obj.is_active:
            return mark_safe('<span class="text-xs text-green-600 bg-green-50 px-2 py-0.5 rounded-full font-bold">有効</span>')
        return mark_safe('<span class="text-xs text-slate-400 bg-slate-50 px-2 py-0.5 rounded-full">無効</span>')

@admin.register(AccountItem)
class AccountItemAdmin(ModelAdmin):
    list_display = ("code", "name", "account_type", "parent")
    list_filter = ("account_type",)
    fieldsets = (
        (None, {
            "fields": (("code", "name"), ("account_type", "parent"), "is_active"),
        }),
    )
