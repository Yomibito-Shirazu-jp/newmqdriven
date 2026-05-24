from django.db import models

class PurchaseOrder(models.Model):
    order_number = models.CharField(max_length=50, unique=True, verbose_name="発注番号")
    order_date = models.DateField(verbose_name="発注日")
    supplier_name = models.CharField(max_length=255, verbose_name="仕入先名")
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="発注総額")
    status = models.CharField(max_length=50, choices=[('draft', '下書き'), ('ordered', '発注済'), ('received', '受入済')], default='draft', verbose_name="ステータス")
    
    class Meta:
        verbose_name = "発注"
        verbose_name_plural = "発注"

    def __str__(self):
        return self.order_number
