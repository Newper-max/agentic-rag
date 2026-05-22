import sys
sys.stdout.reconfigure(encoding='utf-8')

from main import app

print("Checking all registered routes:")
print("=" * 60)
for route in sorted(app.routes, key=lambda r: r.path):
    methods = list(route.methods)
    path = route.path
    method_str = str(methods)
    print(f"{method_str:20} {path}")

print("\n" + "=" * 60)
print("Checking mode routes:")
print("=" * 60)
for route in app.routes:
    if '/mode' in route.path:
        method_str = str(list(route.methods))
        print(f"{method_str:20} {route.path}")
