import json

# Load current data
with open('data/districts.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

existing_names = [f['properties']['name'] for f in data['features']]

# Fallback rectangles for the 5 districts that keep timing out
# Using approximate real positions
fallbacks = [
    ("Stuttgart", "08111", [[9.10, 48.72], [9.27, 48.72], [9.27, 48.84], [9.10, 48.84], [9.10, 48.72]]),
    ("Main-Tauber-Kreis", "08128", [[9.43, 49.33], [9.90, 49.33], [9.90, 49.72], [9.43, 49.72], [9.43, 49.33]]),
    ("Freiburg im Breisgau", "08311", [[7.80, 47.96], [7.92, 47.96], [7.92, 48.05], [7.80, 48.05], [7.80, 47.96]]),
    ("Schwarzwald-Baar-Kreis", "08326", [[8.23, 47.95], [8.60, 47.95], [8.60, 48.20], [8.23, 48.20], [8.23, 47.95]]),
    ("Alb-Donau-Kreis", "08425", [[9.50, 48.23], [10.05, 48.23], [10.05, 48.55], [9.50, 48.55], [9.50, 48.23]])
]

for name, district_id, coords in fallbacks:
    if name not in existing_names:
        data['features'].append({
            'type': 'Feature',
            'properties': {'name': name, 'id': district_id},
            'geometry': {'type': 'Polygon', 'coordinates': [coords]}
        })
        print(f"✓ Added {name} (simplified rectangle)")
    else:
        print(f"  {name} already exists")

# Save
with open('data/districts.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print(f"\nTotal districts: {len(data['features'])}")
