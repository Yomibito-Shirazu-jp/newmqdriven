from django.contrib import admin
from unfold.admin import ModelAdmin
from .models import AILimit, AIUsageLog

@admin.register(AILimit)
class AILimitAdmin(ModelAdmin):
    list_display = ('user', 'feature', 'daily_count_limit', 'monthly_yen_limit', 'enabled')
    list_filter = ('feature', 'enabled')
    search_fields = ('user__username', 'feature')

@admin.register(AIUsageLog)
class AIUsageLogAdmin(ModelAdmin):
    list_display = ('user', 'feature', 'model', 'estimated_cost_yen', 'status', 'created_at')
    list_filter = ('feature', 'model', 'status', 'created_at')
    search_fields = ('user__username', 'feature', 'status')
    readonly_fields = ('created_at',)
