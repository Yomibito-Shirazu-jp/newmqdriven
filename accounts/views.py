from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login as django_login, logout as django_logout
from django.contrib.auth.forms import AuthenticationForm
from django.urls import reverse
from django.conf import settings
import urllib.parse
import os
import requests
from accounts.models import User


def _get_google_oauth_credentials():
    """Read latest credentials from DB (SystemSettings) with env fallback.

    Reading at request-time means admins can update credentials in the settings
    page without restarting the app.
    """
    client_id = ""
    client_secret = ""
    try:
        from system_config.models import SystemSettings
        config = SystemSettings.load()
        client_id = (config.google_oauth_client_id or "").strip()
        client_secret = (config.google_oauth_client_secret or "").strip()
    except Exception:
        pass
    if not client_id:
        client_id = os.getenv("GOOGLE_OAUTH_CLIENT_ID", "") or getattr(settings, "GOOGLE_OAUTH_CLIENT_ID", "")
    if not client_secret:
        client_secret = os.getenv("GOOGLE_OAUTH_CLIENT_SECRET", "") or getattr(settings, "GOOGLE_OAUTH_CLIENT_SECRET", "")
    return client_id, client_secret

def login_view(request):
    if request.user.is_authenticated:
        return redirect("dashboard_index")
        
    error = None
    if request.method == "POST":
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            django_login(request, user)
            next_url = request.GET.get("next", "dashboard_index")
            # Convert simple "dashboard" or "/app/dashboard/" appropriately
            if next_url == "dashboard" or next_url == "/app/dashboard/":
                next_url = "dashboard_index"
            return redirect(next_url)
        else:
            error = "ログインIDまたはパスワードが正しくありません。"
    else:
        form = AuthenticationForm()
        
    return render(request, "registration/login.html", {"form": form, "error": error})

def logout_view(request):
    django_logout(request)
    return redirect("login")

def google_login(request):
    client_id, _ = _get_google_oauth_credentials()
    if not client_id:
        return render(request, "registration/login.html", {
            "error": "Googleログインが未設定です。管理画面の「システム全体設定」からGoogle OAuthクライアントIDとシークレットを設定してください。",
        })
    redirect_uri = request.build_absolute_uri(reverse('google_callback'))
    scope = "openid email profile"
    auth_url = (
        "https://accounts.google.com/o/oauth2/v2/auth?"
        + urllib.parse.urlencode({
            "client_id": client_id,
            "redirect_uri": redirect_uri,
            "response_type": "code",
            "scope": scope,
            "state": "oauth2",
        })
    )
    return redirect(auth_url)

def google_callback(request):
    code = request.GET.get("code")
    if not code:
        return render(request, "registration/login.html", {"error": "Google認証に失敗しました。認証コードが返されませんでした。"})
        
    client_id, client_secret = _get_google_oauth_credentials()
    if not client_id or not client_secret:
        return render(request, "registration/login.html", {
            "error": "Googleログインが未設定です。管理画面の「システム全体設定」からGoogle OAuthクライアントIDとシークレットを設定してください。",
        })
    redirect_uri = request.build_absolute_uri(reverse('google_callback'))
    
    # Token exchange
    token_url = "https://oauth2.googleapis.com/token"
    data = {
        "code": code,
        "client_id": client_id,
        "client_secret": client_secret,
        "redirect_uri": redirect_uri,
        "grant_type": "authorization_code",
    }
    
    try:
        response = requests.post(token_url, data=data, timeout=15)
        if response.status_code != 200:
            return render(request, "registration/login.html", {"error": f"Google認証トークン取得に失敗しました。"})
            
        token_data = response.json()
        access_token = token_data.get("access_token")
        
        # Fetch user info
        userinfo_url = "https://www.googleapis.com/oauth2/v3/userinfo"
        headers = {"Authorization": f"Bearer {access_token}"}
        userinfo_res = requests.get(userinfo_url, headers=headers, timeout=15)
        if userinfo_res.status_code != 200:
            return render(request, "registration/login.html", {"error": "Googleユーザー情報の取得に失敗しました。"})
            
        userinfo = userinfo_res.json()
        email = userinfo.get("email")
        
        if not email:
            return render(request, "registration/login.html", {"error": "Googleからメールアドレスが返されませんでした。"})
            
        # Find or create user
        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            # Create a user matching their Google email
            username = email
            user = User.objects.create_user(
                username=username,
                email=email,
                is_staff=True,
                is_superuser=True, # Allow fully featured operations
            )
            user.set_unusable_password()
            user.save()
            
        # Ensure the user has staff privileges to see the dashboard / admin
        if not user.is_staff:
            user.is_staff = True
            user.save()
            
        # Log the user in
        django_login(request, user)
        return redirect("dashboard_index")
    except Exception as e:
        return render(request, "registration/login.html", {"error": f"Googleログイン処理中にエラーが発生しました: {str(e)}"})
