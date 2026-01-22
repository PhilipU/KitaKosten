import json

# Load current data
with open('data/districts.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Districts to remove (simplified rectangles)
to_remove = [
    "Stuttgart",
    "Main-Tauber-Kreis",
    "Freiburg im Breisgau",
    "Schwarzwald-Baar-Kreis",
    "Alb-Donau-Kreis"
]

# Filter out the rectangles
original_count = len(data['features'])
data['features'] = [f for f in data['features'] if f['properties']['name'] not in to_remove]
removed_count = original_count - len(data['features'])

# Save
with open('data/districts.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print(f"Removed {removed_count} simplified rectangle districts")
print(f"Remaining districts: {len(data['features'])}")
for name in to_remove:
    if name not in [f['properties']['name'] for f in data['features']]:
        print(f"  ✓ Removed: {name}")
