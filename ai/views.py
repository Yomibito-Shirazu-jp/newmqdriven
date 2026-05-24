import os
import json
import subprocess
import csv
import io
import tempfile
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.conf import settings
from .services import GeminiService
from google import genai
from google.genai import types

INDUSTRY_PRESETS = {
    "printing": "印刷業: 見積管理、用紙種別、加工仕様、ジョブ番号、限界利益(MQ)管理を重視。",
    "construction": "建設・不動産: 工期管理、現場写真、外注費管理、進捗率、物件住所、施主情報。",
    "retail": "小売・EC: 在庫管理、SKU、カテゴリ、顧客ランク、販売履歴、ポイント管理。",
    "consulting": "コンサル・専門職: プロジェクト工数、稼働時間、フェーズ管理、請求マイルストーン。",
    "medical": "医療・クリニック: 患者管理、再診予約、診療科目、電子カルテ連携、薬品在庫。",
    "restaurant": "飲食・店舗: メニュー管理、アレルギー、仕入先、予約台帳、POSデータ連携。"
}

def get_existing_apps():
    apps = []
    for item in os.listdir(settings.BASE_DIR):
        if os.path.isdir(os.path.join(settings.BASE_DIR, item)):
            if os.path.exists(os.path.join(settings.BASE_DIR, item, "apps.py")):
                if item not in ["ai", "config", "static", "templates"]:
                    apps.append(item)
    return apps

def get_app_models_code(app_name):
    path = os.path.join(settings.BASE_DIR, app_name, "models.py")
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            return f.read()
    return ""

@login_required
def ai_builder(request):
    result_message = ""
    target_app = ""
    apps = get_existing_apps()
    
    if request.method == "POST":
        target_app = request.POST.get("target_app")
        new_app_name = request.POST.get("new_app_name")
        system_purpose = request.POST.get("system_purpose", "")
        industry = request.POST.get("industry", "")
        context_data = request.POST.get("context_data", "")
        user_prompt = request.POST.get("prompt", "")
        csv_file = request.FILES.get("csv_file")
        db_url = request.POST.get("db_url")
        
        app_name = target_app if target_app != "NEW" else new_app_name
        
        preset_info = INDUSTRY_PRESETS.get(industry, "")
        
        # 1. DB Introspection
        if db_url:
            try:
                with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as tmp:
                    tmp_name = tmp.name
                    tmp.write(f"import os\nfrom pathlib import Path\nimport dj_database_url\nBASE_DIR = Path('{settings.BASE_DIR}')\nSECRET_KEY = 'temp'\nINSTALLED_APPS = ['django.contrib.contenttypes']\nDATABASES = {{'default': dj_database_url.config(default='{db_url}')}}\n")
                env = os.environ.copy()
                env["DJANGO_SETTINGS_MODULE"] = os.path.basename(tmp_name).replace(".py", "")
                env["PYTHONPATH"] = os.path.dirname(tmp_name) + os.pathsep + str(settings.BASE_DIR)
                proc = subprocess.run([settings.VENV_PYTHON, "-m", "django", "inspectdb"], env=env, capture_output=True, text=True)
                os.unlink(tmp_name)
                if proc.returncode == 0:
                    context_data += f"\n【DB解析結果】\n{proc.stdout}"
            except: pass

        # 2. CSV
        if csv_file:
            try:
                decoded = csv_file.read().decode('utf-8-sig')
                reader = csv.reader(io.StringIO(decoded))
                header = next(reader)
                context_data += f"\n【CSVヘッダー】: {header}"
            except: pass

        # 3. AI Generation
        if app_name:
            gemini = GeminiService()
            if not gemini.client:
                return render(request, "ai/builder.html", {"result_message": "APIキー未設定", "apps": apps})
            
            system_instruction = f"""
あなたは Django 自律型アーキテクトです。以下の要件に基づき、models.py と admin.py を生成してください。

【システム全体の目的】: {system_purpose}
【業種プリセット】: {preset_info}

【基本ルール】
1. 業種に特化した「必要最低限の標準項目」をAIの判断で追加してください（例: 印刷業なら用紙や加工、建設業なら現場名や工期など）。
2. 日本語の verbose_name を全フィールドに適用。
3. Unfold Admin を使用。
4. JSONで出力。
"""
            full_prompt = f"対象アプリ: {app_name}\n指示: {user_prompt}\n追加データ: {context_data}"
            
            schema = {
                "type": "OBJECT",
                "properties": {
                    "models_code": {"type": "STRING"},
                    "admin_code": {"type": "STRING"}
                },
                "required": ["models_code", "admin_code"]
            }

            try:
                response = gemini.client.models.generate_content(
                    model=gemini.model_name,
                    contents=full_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_instruction,
                        response_mime_type="application/json",
                        response_schema=schema,
                    ),
                )
                output = json.loads(response.text)
                
                app_dir = os.path.join(settings.BASE_DIR, app_name)
                if not os.path.exists(app_dir):
                    subprocess.run([settings.VENV_PYTHON, "manage.py", "startapp", app_name], cwd=settings.BASE_DIR)
                
                with open(os.path.join(app_dir, "models.py"), "w", encoding="utf-8") as f: f.write(output["models_code"])
                with open(os.path.join(app_dir, "admin.py"), "w", encoding="utf-8") as f: f.write(output["admin_code"])
                
                subprocess.run([settings.VENV_PYTHON, "manage.py", "makemigrations", app_name], cwd=settings.BASE_DIR)
                subprocess.run([settings.VENV_PYTHON, "manage.py", "migrate"], cwd=settings.BASE_DIR)
                
                result_message = f"🎉 {app_name} が構築されました。{industry}業向けの標準項目を自動的に組み込んでいます。"
            except Exception as e:
                result_message = f"❌ エラー: {str(e)}"

    return render(request, "ai/builder.html", {"result_message": result_message, "apps": apps})
