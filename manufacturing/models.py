from django.db import models

class ManufacturingOrder(models.Model):
    mo_number = models.CharField(max_length=50, unique=True, verbose_name="製造指図番号")
    product_name = models.CharField(max_length=255, verbose_name="製造品名")
    quantity = models.IntegerField(verbose_name="製造数量")
    due_date = models.DateField(verbose_name="完了予定日")
    status = models.CharField(max_length=50, choices=[('planned', '計画中'), ('in_progress', '製造中'), ('completed', '完了')], default='planned', verbose_name="ステータス")

    class Meta:
        verbose_name = "製造指図"
        verbose_name_plural = "製造指図"

    def __str__(self):
        return self.mo_number
