"""One-shot script: ensure a superuser admin/admin exists in the connected DB."""
import os
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
django.setup()

from django.contrib.auth import get_user_model
from django.db import connection

User = get_user_model()

print("--- Existing users (top 20) ---")
for u in User.objects.all().order_by("id")[:20]:
    print(f"id={u.id} username={u.username!r} email={u.email!r} is_superuser={u.is_superuser} is_staff={u.is_staff}")

# Try to fetch existing admin
try:
    user = User.objects.get(username="admin")
    print("\nFound existing 'admin' user. Updating password and elevating.")
    created = False
except User.DoesNotExist:
    # Resync the PK sequence first, then create
    table = User._meta.db_table
    with connection.cursor() as c:
        c.execute(f"SELECT setval(pg_get_serial_sequence('{table}', 'id'), COALESCE((SELECT MAX(id) FROM {table}), 0) + 1, false);")
    user = User(username="admin", email="admin@example.com")
    created = True

user.email = user.email or "admin@example.com"
user.is_staff = True
user.is_superuser = True
user.is_active = True
user.set_password("admin")
user.save()
print("\n", "CREATED" if created else "UPDATED", "->", "id=", user.id, "username=", user.username)
