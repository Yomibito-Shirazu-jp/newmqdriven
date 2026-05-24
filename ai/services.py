import os
from google import genai
from django.conf import settings
from system_config.models import SystemSettings

class GeminiService:
    def __init__(self):
        config = SystemSettings.load()
        # システム設定または環境変数からAPIキーを取得
        self.api_key = config.gemini_api_key or os.getenv("GEMINI_API_KEY")
        self.model_name = "gemini-2.0-flash"
        
        if self.api_key:
            self.client = genai.Client(api_key=self.api_key)
        else:
            self.client = None

def get_gemini_client():
    service = GeminiService()
    return service.client

def analyze_user_profile(user):
    service = GeminiService()
    if not service.client:
        return "APIキーが設定されていないため、分析できません。"

    prompt = f"""
    以下のユーザー情報を分析し、ERPシステムにふさわしい「強み要約」と「期待スコア(0-100)」を判定してください。
    名前: {user.get_full_name()}
    部署: {user.department.name if user.department else '未所属'}
    役割: {user.role_type.name if user.role_type else '未定義'}
    社員番号: {user.employee_id}
    
    出力形式:
    要約: [ここに要約文]
    スコア: [数値のみ]
    """
    
    try:
        response = service.client.models.generate_content(
            model=service.model_name,
            contents=prompt
        )
        return response.text
    except Exception as e:
        return f"エラーが発生しました: {str(e)}"
