from django.db import models
from django.conf import settings
from masters.models import Customer, AccountItem

class PaymentRecipient(models.Model):
    name = models.CharField(max_length=255, verbose_name="支払先名")
    bank_name = models.CharField(max_length=255, null=True, blank=True, verbose_name="銀行名")
    branch_name = models.CharField(max_length=255, null=True, blank=True, verbose_name="支店名")
    account_type = models.CharField(max_length=50, null=True, blank=True, verbose_name="口座種別")
    account_number = models.CharField(max_length=50, null=True, blank=True, verbose_name="口座番号")
    account_holder = models.CharField(max_length=255, null=True, blank=True, verbose_name="口座名義")
    contact_person = models.CharField(max_length=255, null=True, blank=True, verbose_name="担当者")
    phone = models.CharField(max_length=50, null=True, blank=True, verbose_name="電話番号")
    email = models.EmailField(null=True, blank=True, verbose_name="メールアドレス")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "支払先"
        verbose_name_plural = "支払先"

    def __str__(self):
        return self.name

class PurchaseOrder(models.Model):
    order_number = models.CharField(max_length=50, unique=True, verbose_name="発注番号")
    supplier = models.ForeignKey(PaymentRecipient, on_delete=models.CASCADE, verbose_name="仕入先")
    status = models.CharField(max_length=50, default="発注済", verbose_name="ステータス")
    total_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="合計金額")
    order_date = models.DateField(verbose_name="発注日")
    expected_delivery_date = models.DateField(null=True, blank=True, verbose_name="納品予定日")
    notes = models.TextField(null=True, blank=True, verbose_name="備考")

    class Meta:
        verbose_name = "仕入発注"
        verbose_name_plural = "仕入発注"

    def __str__(self):
        return self.order_number

class Invoice(models.Model):
    invoice_code = models.CharField(max_length=50, unique=True, verbose_name="請求番号")
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, verbose_name="顧客")
    invoice_date = models.DateField(verbose_name="請求日")
    due_date = models.DateField(verbose_name="支払期日")
    
    # 金額詳細
    subtotal_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="税抜金額")
    tax_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="消費税額")
    total_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="税込合計")
    
    status = models.CharField(max_length=50, default="未請求", verbose_name="ステータス")
    
    # OCR・メタデータ
    image_no = models.CharField(max_length=100, null=True, blank=True, verbose_name="画像番号")
    vendor_name = models.CharField(max_length=255, null=True, blank=True, verbose_name="発行元名称")
    registration_number = models.CharField(max_length=100, null=True, blank=True, verbose_name="登録番号(インボイス)")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "売上請求"
        verbose_name_plural = "売上請求"

    def __str__(self):
        return self.invoice_code

class JournalEntry(models.Model):
    entry_number = models.CharField(max_length=255, unique=True, null=True, blank=True, verbose_name="伝票番号")
    entry_date = models.DateField(verbose_name="計上日")
    description = models.TextField(null=True, blank=True, verbose_name="摘要")
    status = models.CharField(max_length=255, default="draft", verbose_name="ステータス")
    
    total_debit = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="借方合計")
    total_credit = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="貸方合計")
    
    created_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "仕訳伝票"
        verbose_name_plural = "仕訳伝票"

    def __str__(self):
        return f"{self.entry_date} - {self.description[:30]}"

class JournalEntryLine(models.Model):
    journal_entry = models.ForeignKey(JournalEntry, on_delete=models.CASCADE, related_name='lines', verbose_name="仕訳伝票")
    account = models.ForeignKey(AccountItem, on_delete=models.PROTECT, verbose_name="勘定科目")
    description = models.TextField(null=True, blank=True, verbose_name="摘要")
    debit_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="借方金額")
    credit_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="貸方金額")

    class Meta:
        verbose_name = "仕訳明細"
        verbose_name_plural = "仕訳明細"

class FixedCost(models.Model):
    category = models.CharField(max_length=100, verbose_name="カテゴリ")
    description = models.CharField(max_length=255, verbose_name="内容")
    monthly_amount = models.DecimalField(max_digits=15, decimal_places=2, verbose_name="月額固定費")
    recipient = models.ForeignKey(PaymentRecipient, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="支払先")
    
    # 固定費内訳（分析用）
    labor_cost = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="人件費分")
    rent_cost = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="家賃分")
    other_cost = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="その他固定費分")
    
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "固定費"
        verbose_name_plural = "固定費"

    def __str__(self):
        return self.description
