"""Smoke-test every admin list page + add page + a few user-facing URLs.

Reports any URL returning >= 400. GET only (read-only).
"""
import os
import sys
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

# Strip whitenoise from middleware (only needed when running locally without it installed).
from django.conf import settings as _settings
_settings.MIDDLEWARE = [m for m in _settings.MIDDLEWARE if "whitenoise" not in m.lower()]

from django.test import Client
from django.contrib.auth import get_user_model
from django.apps import apps

User = get_user_model()

# Ensure an admin/admin login exists
admin_user = User.objects.filter(is_superuser=True).order_by("id").first()
if not admin_user:
    print("NO SUPERUSER FOUND; aborting", file=sys.stderr)
    sys.exit(2)

client = Client()
client.force_login(admin_user)

results = []

# All admin list pages
admin_apps = [
    "accounts", "masters", "sales", "approvals", "accounting",
    "system_config",
]
seen = set()
for app_label in admin_apps:
    try:
        app_config = apps.get_app_config(app_label)
    except LookupError:
        continue
    for model in app_config.get_models():
        url = f"/admin/{app_label}/{model._meta.model_name}/"
        if url in seen:
            continue
        seen.add(url)
        results.append(("LIST", url, client.get(url, follow=False)))
        # add page
        add_url = f"/admin/{app_label}/{model._meta.model_name}/add/"
        results.append(("ADD ", add_url, client.get(add_url, follow=False)))

# Try fetching one detail page per model (if any record exists)
for app_label in admin_apps:
    try:
        app_config = apps.get_app_config(app_label)
    except LookupError:
        continue
    for model in app_config.get_models():
        first_obj = model.objects.order_by("pk").first()
        if first_obj is None:
            continue
        url = f"/admin/{app_label}/{model._meta.model_name}/{first_obj.pk}/change/"
        results.append(("EDIT", url, client.get(url, follow=False)))

# user-facing paths
for url in ["/", "/app/dashboard/", "/app/ai/builder/", "/accounts/login/"]:
    results.append(("APP ", url, client.get(url, follow=False)))

# Report
print("=" * 80)
errors = []
for kind, url, resp in results:
    status = resp.status_code
    mark = "OK " if status < 400 else "ERR"
    print(f"{mark} {kind} {status} {url}")
    if status >= 500:
        errors.append((kind, url, status, resp))
    elif status == 400:
        errors.append((kind, url, status, resp))

print("=" * 80)
print(f"Total: {len(results)}  Failed (>=500 or 400): {len(errors)}")
for kind, url, status, resp in errors:
    print(f"\n--- {kind} {status} {url} ---")
    content = resp.content.decode("utf-8", errors="replace")
    # Try to extract exception value if DEBUG page
    if "<pre " in content:
        # rough extraction
        for line in content.splitlines():
            if "Exception" in line or "Error" in line or "Traceback" in line:
                print(line.strip()[:300])
    else:
        print(content[:500])
