from django.db import models

class CustomerRank(models.Model):
    id = models.CharField(max_length=10, primary_key=True, verbose_name="ランクID")  # 'S', 'A', 'B' etc.
    name = models.CharField(max_length=100, verbose_name="ランク名")
    default_markup = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True, verbose_name="標準マージン")
    description = models.TextField(null=True, blank=True, verbose_name="説明")

    class Meta:
        verbose_name = "顧客ランク"
        verbose_name_plural = "顧客ランク"

    def __str__(self):
        return self.name

class Customer(models.Model):
    customer_code = models.CharField(max_length=50, unique=True, null=True, blank=True, verbose_name="顧客コード")
    customer_name = models.CharField(max_length=255, verbose_name="顧客名")
    customer_name_kana = models.CharField(max_length=255, null=True, blank=True, verbose_name="顧客名（カナ）")
    rank = models.ForeignKey(CustomerRank, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="ランク")
    
    # 住所・連絡先
    post_code = models.CharField(max_length=10, null=True, blank=True, verbose_name="郵便番号")
    address = models.CharField(max_length=500, null=True, blank=True, verbose_name="住所")
    phone_number = models.CharField(max_length=50, null=True, blank=True, verbose_name="電話番号")
    fax_number = models.CharField(max_length=50, null=True, blank=True, verbose_name="FAX")
    email = models.EmailField(max_length=255, null=True, blank=True, verbose_name="メールアドレス")
    website_url = models.URLField(max_length=255, null=True, blank=True, verbose_name="ウェブサイト")
    
    # 取引・支払条件
    closing_day = models.CharField(max_length=50, null=True, blank=True, verbose_name="締日")
    pay_day = models.CharField(max_length=50, null=True, blank=True, verbose_name="支払日")
    recovery_method = models.CharField(max_length=100, null=True, blank=True, verbose_name="回収方法")
    
    # 組織・担当者
    representative_name = models.CharField(max_length=255, null=True, blank=True, verbose_name="代表者名")
    representative_title = models.CharField(max_length=255, null=True, blank=True, verbose_name="代表者役職")
    customer_division = models.CharField(max_length=100, null=True, blank=True, verbose_name="顧客区分")
    sales_type = models.CharField(max_length=100, null=True, blank=True, verbose_name="売上区分")
    
    # 銀行情報
    bank_name = models.CharField(max_length=255, null=True, blank=True, verbose_name="銀行名")
    branch_name = models.CharField(max_length=255, null=True, blank=True, verbose_name="支店名")
    branch_code = models.CharField(max_length=50, null=True, blank=True, verbose_name="支店コード")
    account_no = models.CharField(max_length=50, null=True, blank=True, verbose_name="口座番号")
    account_name_kana = models.CharField(max_length=255, null=True, blank=True, verbose_name="口座名義（カナ）")
    
    # その他
    note = models.TextField(null=True, blank=True, verbose_name="備考")
    ai_analysis = models.TextField(null=True, blank=True, verbose_name="AI分析結果")
    is_customer_chart = models.BooleanField(default=False, verbose_name="チャート表示対象")
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="作成日時")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新日時")

    class Meta:
        verbose_name = "顧客"
        verbose_name_plural = "顧客"

    def __str__(self):
        return f"[{self.customer_code}] {self.customer_name}"

class Product(models.Model):
    code = models.CharField(max_length=50, unique=True, verbose_name="商品コード")
    name = models.CharField(max_length=255, verbose_name="商品名")
    category = models.CharField(max_length=100, null=True, blank=True, verbose_name="カテゴリ")
    standard_price = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True, verbose_name="標準単価")
    description = models.TextField(null=True, blank=True, verbose_name="説明")
    is_active = models.BooleanField(default=True, verbose_name="有効")

    class Meta:
        verbose_name = "商品"
        verbose_name_plural = "商品"

    def __str__(self):
        return f"[{self.code}] {self.name}"

class AccountItem(models.Model):
    code = models.CharField(max_length=50, unique=True, verbose_name="勘定科目コード")
    name = models.CharField(max_length=255, verbose_name="勘定科目名")
    account_type = models.CharField(max_length=100, null=True, blank=True, verbose_name="区分")
    parent = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='children', verbose_name="親科目")
    is_active = models.BooleanField(default=True, verbose_name="有効")

    class Meta:
        verbose_name = "勘定科目"
        verbose_name_plural = "勘定科目"

    def __str__(self):
        return f"[{self.code}] {self.name}"
