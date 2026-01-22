import json

# Load districts
with open('../data/districts.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

# Find all Karlsruhe districts
karlsruhe_districts = [f for f in data['features'] if 'Karlsruhe' in f['properties']['name']]

print(f"Found {len(karlsruhe_districts)} Karlsruhe districts:\n")

for district in karlsruhe_districts:
    name = district['properties']['name']
    district_id = district['properties']['id']
    coords = district['geometry']['coordinates'][0]
    coord_count = len(coords)
    
    print(f"Name: {name}")
    print(f"ID: {district_id}")
    print(f"Coordinates: {coord_count}")
    print(f"First coord: {coords[0]}")
    print(f"Last coord: {coords[-1]}")
    print(f"Closed: {coords[0] == coords[-1]}")
    print()

# Expected IDs
print("\nExpected Baden-Württemberg district IDs 082xx:")
print("08211 - Baden-Baden")
print("08212 - Karlsruhe (Stadt)")
print("08215 - Karlsruhe (Landkreis)")
print("08216 - Rastatt")
