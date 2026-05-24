from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import User
from ai.services import analyze_user_profile

@receiver(post_save, sender=User)
def auto_analyze_on_save(sender, instance, created, **kwargs):
    """
    ユーザーが新規作成された際、または重要な情報が更新された際、
    AIが自動的に介入して特性分析を実行する「自律型アクション」。
    """
    if created or not instance.ai_profile_summary:
        # 非同期で実行したいが、まずは直列で確実に動作させる
        result = analyze_user_profile(instance)
        
        # 解析結果の反映
        instance.ai_profile_summary = result
        if "スコア:" in result:
            try:
                score_str = result.split("スコア:")[1].strip().split()[0]
                instance.ai_performance_score = int(score_str)
            except:
                pass
        
        # 再保存（シグナルの無限ループを防ぐため、updateを使用）
        User.objects.filter(pk=instance.pk).update(
            ai_profile_summary=instance.ai_profile_summary,
            ai_performance_score=instance.ai_performance_score
        )
