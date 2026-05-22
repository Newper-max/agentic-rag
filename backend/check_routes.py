import sys
sys.stdout.reconfigure(encoding='utf-8')

sys.path.insert(0, 'c:\\Users\\汪总\\Desktop\\Nexus\\backend')

from main import app

print("All registered routes:")
print("=" * 60)

# 先排序
sorted_routes = sorted(app.routes, key=lambda r: r.path)

for route in sorted_routes:
    methods = list(route.methods)
    path = route.path
    method_str = str(methods)
    print(f"{method_str:25} {path}")

print("\n" + "=" * 60)
print("Looking for mode routes:")
print("=" * 60)

found = False
for route in app.routes:
    if '/mode/' in route.path or '/openclaw/' in route.path:
        print(f"Found: {list(route.methods):20} {route.path}")
        found = True

if not found:
    print("NO MODE ROUTES FOUND!")
