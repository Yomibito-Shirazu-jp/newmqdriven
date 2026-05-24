from django.db import models

class InventoryItem(models.Model):
    item_code = models.CharField(max_length=50, unique=True, verbose_name="品目コード")
    name = models.CharField(max_length=255, verbose_name="品目名")
    quantity = models.IntegerField(default=0, verbose_name="在庫数")
    location = models.CharField(max_length=100, null=True, blank=True, verbose_name="保管場所")

    class Meta:
        verbose_name = "在庫品目"
        verbose_name_plural = "在庫品目"

    def __str__(self):
        return self.name
