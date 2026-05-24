from django.contrib import admin
from django.utils.html import format_html
from unfold.admin import ModelAdmin, TabularInline
from .models import PaymentRecipient, PurchaseOrder, Invoice, JournalEntry, JournalEntryLine, FixedCost

class JournalEntryLineInline(TabularInline):
    model = JournalEntryLine
    extra = 2
    tab = True
    verbose_name = "仕訳明細"
    verbose_name_plural = "仕訳明細"

@admin.register(PaymentRecipient)
class PaymentRecipientAdmin(ModelAdmin):
    list_display = ("name", "bank_info", "contact_info")
    search_fields = ("name", "bank_name", "account_holder")
    
    @admin.display(description="口座情報")
    def bank_info(self, obj):
        if not obj.bank_name: return "-"
        return format_html(
            '<div class="text-xs text-slate-800">{} {}</div>'
            '<div class="text-[10px] text-slate-500">{}: {} / {}</div>',
            obj.bank_name, obj.branch_name or "",
            obj.account_type or "普通", obj.account_number or "", obj.account_holder or ""
        )

    @admin.display(description="連絡先")
    def contact_info(self, obj):
        return format_html(
            '<div class="text-xs">📞 {}</div>'
            '<div class="text-[10px] text-slate-400">✉️ {}</div>',
            obj.phone or "-", obj.email or "-"
        )

@admin.register(PurchaseOrder)
class PurchaseOrderAdmin(ModelAdmin):
    list_display = ("order_number", "supplier", "status_badge", "price_display", "order_date")
    list_filter = ("status", "order_date")
    search_fields = ("order_number", "supplier__name")

    @admin.display(description="ステータス")
    def status_badge(self, obj):
        colors = {
            '発注済': 'bg-blue-100 text-blue-800 border-blue-200',
            '納品済': 'bg-green-100 text-green-800 border-green-200',
            'キャンセル': 'bg-red-100 text-red-800 border-red-200',
        }
        cls = colors.get(obj.status, 'bg-slate-100 text-slate-800 border-slate-200')
        return format_html('<span class="px-2 py-0.5 border rounded-md text-[10px] font-bold {}">{}</span>', cls, obj.status)

    @admin.display(description="発注金額")
    def price_display(self, obj):
        return format_html('<span class="font-mono text-xs font-bold text-slate-900">¥{}</span>', f"{obj.total_amount:,}")

@admin.register(Invoice)
class InvoiceAdmin(ModelAdmin):
    list_display = ("invoice_code", "customer_info", "invoice_date", "total_badge", "status_badge")
    list_filter = ("status", "invoice_date")
    search_fields = ("invoice_code", "customer__customer_name", "vendor_name")
    
    fieldsets = (
        ("基本情報", {
            "fields": (
                ("invoice_code", "customer"),
                ("invoice_date", "due_date"),
                "status",
            )
        }),
        ("金額詳細", {
            "fields": (
                ("subtotal_amount", "tax_amount", "total_amount"),
            )
        }),
        ("OCR・インボイス情報", {
            "classes": ("tab",),
            "fields": ("image_no", "vendor_name", "registration_number"),
        }),
    )

    @admin.display(description="顧客情報")
    def customer_info(self, obj):
        return format_html('<b>{}</b>', obj.customer.customer_name)

    @admin.display(description="ステータス")
    def status_badge(self, obj):
        colors = {
            '未請求': 'bg-slate-100 text-slate-800 border-slate-200',
            '請求済': 'bg-blue-100 text-blue-800 border-blue-200',
            '回収済': 'bg-green-100 text-green-800 border-green-200',
            '延滞': 'bg-red-100 text-red-800 border-red-200',
        }
        cls = colors.get(obj.status, 'bg-slate-100 text-slate-800 border-slate-200')
        return format_html('<span class="px-2 py-0.5 border rounded-md text-[10px] font-bold {}">{}</span>', cls, obj.status)

    @admin.display(description="税込金額")
    def total_badge(self, obj):
        return format_html('<span class="font-mono text-xs font-bold text-slate-950">¥{}</span>', f"{obj.total_amount:,}")

@admin.register(JournalEntry)
class JournalEntryAdmin(ModelAdmin):
    list_display = ("entry_number", "entry_date", "description", "debit_credit_display", "status_badge")
    list_filter = ("status", "entry_date")
    search_fields = ("entry_number", "description")
    inlines = [JournalEntryLineInline]

    fieldsets = (
        ("伝票基本情報", {
            "fields": (
                ("entry_number", "entry_date"),
                "description",
                "status",
            ),
        }),
        ("金額合計 (自動計算)", {
            "fields": (
                ("total_debit", "total_credit"),
            ),
        }),
    )

    @admin.display(description="借方 / 貸方")
    def debit_credit_display(self, obj):
        is_matched = obj.total_debit == obj.total_credit
        color = "text-green-600" if is_matched else "text-red-600 font-bold"
        matched_label = "" if is_matched else " ⚠️不一致"
        return format_html(
            '<div class="text-xs font-mono text-right">'
            '借: ¥{}<br>貸: ¥{} <span class="text-[10px] {}">{}</span>'
            '</div>',
            f"{obj.total_debit:,}", f"{obj.total_credit:,}", color, matched_label
        )

    @admin.display(description="ステータス")
    def status_badge(self, obj):
        colors = {
            'draft': 'bg-slate-100 text-slate-800 border-slate-200',
            'posted': 'bg-green-100 text-green-800 border-green-200',
        }
        cls = colors.get(obj.status, 'bg-slate-100 text-slate-800 border-slate-200')
        label = '下書き' if obj.status == 'draft' else '記帳済'
        return format_html('<span class="px-2 py-0.5 border rounded-md text-[10px] font-bold {}">{}</span>', cls, label)

@admin.register(FixedCost)
class FixedCostAdmin(ModelAdmin):
    list_display = ("description", "category_badge", "monthly_amount_display", "recipient")
    list_filter = ("category",)
    
    fieldsets = (
        ("基本情報", {
            "fields": (
                ("category", "description"),
                ("monthly_amount", "recipient"),
            )
        }),
        ("固定費内訳（分析用）", {
            "classes": ("tab",),
            "fields": (
                ("labor_cost", "rent_cost", "other_cost"),
            )
        }),
    )

    @admin.display(description="月額固定費")
    def monthly_amount_display(self, obj):
        return format_html('<span class="font-mono text-xs font-bold text-red-600">¥{}</span>', f"{obj.monthly_amount:,}")

    @admin.display(description="カテゴリ")
    def category_badge(self, obj):
        return format_html('<span class="text-[10px] bg-slate-100 border border-slate-200 px-1.5 py-0.5 rounded text-slate-700">{}</span>', obj.category)
