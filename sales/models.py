from django.db import models
from django.conf import settings
from masters.models import Customer

class Lead(models.Model):
    name = models.CharField(max_length=255, null=True, blank=True, verbose_name="氏名")
    company = models.CharField(max_length=255, null=True, blank=True, verbose_name="会社名")
    email = models.EmailField(null=True, blank=True, verbose_name="メールアドレス")
    phone = models.CharField(max_length=50, null=True, blank=True, verbose_name="電話番号")
    status = models.CharField(max_length=50, default="未対応", verbose_name="ステータス")
    
    # 案件・スコアリング
    estimated_value = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True, verbose_name="予想案件額")
    actual_value = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True, verbose_name="実績案件額")
    lead_score = models.IntegerField(default=0, verbose_name="リードスコア")
    conversion_probability = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True, verbose_name="商談化確率")
    expected_close_date = models.DateField(null=True, blank=True, verbose_name="成約予定日")
    
    # マーケティング・流入元
    source = models.CharField(max_length=100, null=True, blank=True, verbose_name="流入元")
    utm_campaign = models.CharField(max_length=255, null=True, blank=True, verbose_name="UTMキャンペーン")
    utm_source = models.CharField(max_length=255, null=True, blank=True, verbose_name="UTMソース")
    utm_medium = models.CharField(max_length=255, null=True, blank=True, verbose_name="UTMメディア")
    
    # AI分析・メモ
    ai_investigation = models.TextField(null=True, blank=True, verbose_name="AI調査結果")
    ai_draft_proposal = models.TextField(null=True, blank=True, verbose_name="AI提案ドラフト")
    notes = models.TextField(null=True, blank=True, verbose_name="備考")
    
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="担当者")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="作成日時")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新日時")

    class Meta:
        verbose_name = "リード"
        verbose_name_plural = "リード"

    def __str__(self):
        return self.name or self.company or "名称未設定リード"

class Project(models.Model):
    project_code = models.CharField(max_length=50, unique=True, null=True, blank=True, verbose_name="プロジェクトコード")
    project_name = models.CharField(max_length=255, verbose_name="プロジェクト名")
    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, verbose_name="顧客")
    sales_user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="営業担当")
    status = models.CharField(max_length=50, default="進行中", verbose_name="ステータス")
    
    delivery_date = models.DateField(null=True, blank=True, verbose_name="納品希望日")
    amount = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="合計売上高(PQ)")
    total_cost = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="合計変動費(VQ)")
    
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="作成日時")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新日時")

    class Meta:
        verbose_name = "プロジェクト"
        verbose_name_plural = "プロジェクト"

    def __str__(self):
        return f"[{self.project_code}] {self.project_name}"

class Estimate(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='estimates', verbose_name="プロジェクト")
    estimate_number = models.CharField(max_length=50, unique=True, null=True, blank=True, verbose_name="見積番号")
    pattern_name = models.CharField(max_length=255, null=True, blank=True, verbose_name="パターン名")
    title = models.CharField(max_length=255, verbose_name="件名")
    status = models.CharField(max_length=50, default="見積中", verbose_name="ステータス")
    
    # 納品・支払条件
    delivery_place = models.CharField(max_length=255, null=True, blank=True, verbose_name="納入場所")
    transaction_method = models.CharField(max_length=100, null=True, blank=True, verbose_name="取引方法")
    valid_until = models.DateField(null=True, blank=True, verbose_name="有効期限")
    specification = models.TextField(null=True, blank=True, verbose_name="仕様詳細")
    
    # 金額・MQ分析
    subtotal = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="小計(PQ)")
    consumption_tax = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="消費税")
    total = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="税込合計")
    variable_cost = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="変動費(VQ)")
    mq_amount = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="限界利益(MQ)")
    mq_rate = models.DecimalField(max_digits=5, decimal_places=2, default=0, verbose_name="限界利益率")
    
    note = models.TextField(null=True, blank=True, verbose_name="備考")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="作成日時")

    class Meta:
        verbose_name = "見積"
        verbose_name_plural = "見積"

    def __str__(self):
        return f"{self.estimate_number} - {self.title}"

class EstimateItem(models.Model):
    estimate = models.ForeignKey(Estimate, on_delete=models.CASCADE, related_name='items', verbose_name="見積")
    name = models.CharField(max_length=255, verbose_name="項目名")
    description = models.TextField(null=True, blank=True, verbose_name="仕様/詳細")
    quantity = models.DecimalField(max_digits=15, decimal_places=2, default=1, verbose_name="数量")
    unit = models.CharField(max_length=50, default="個", verbose_name="単位")
    unit_price = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="単価")
    amount = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="金額(PQ)")
    variable_cost = models.DecimalField(max_digits=15, decimal_places=2, default=0, verbose_name="変動費(VQ)")

    class Meta:
        verbose_name = "見積明細"
        verbose_name_plural = "見積明細"

class Job(models.Model):
    project = models.ForeignKey(Project, on_delete=models.CASCADE, related_name='jobs', verbose_name="プロジェクト")
    job_number = models.IntegerField(unique=True, null=True, blank=True, verbose_name="ジョブ番号")
    title = models.CharField(max_length=255, verbose_name="作業件名")
    status = models.CharField(max_length=50, default="進行中", verbose_name="ステータス")
    due_date = models.DateField(null=True, blank=True, verbose_name="納期")
    quantity = models.IntegerField(default=0, verbose_name="数量")
    
    paper_type = models.CharField(max_length=255, null=True, blank=True, verbose_name="用紙")
    finishing = models.CharField(max_length=255, null=True, blank=True, verbose_name="加工")
    details = models.TextField(null=True, blank=True, verbose_name="作業詳細")
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "ジョブ/作業"
        verbose_name_plural = "ジョブ/作業"

    def __str__(self):
        return f"#{self.job_number} {self.title}"
