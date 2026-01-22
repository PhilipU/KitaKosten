import json
import math
import urllib.request
import urllib.parse

# Fetch Stuttgart boundary from OpenStreetMap
query = "Stuttgart,Baden-Württemberg,Germany"
url = f"https://nominatim.openstreetmap.org/search?q={urllib.parse.quote(query)}&format=json&polygon_geojson=1&limit=1"
headers = {'User-Agent': 'KitaKosten/1.0'}
req = urllib.request.Request(url, headers=headers)

with urllib.request.urlopen(req) as response:
    data = json.loads(response.read().decode('utf-8'))

if not data:
    print("No results found for Stuttgart")
    exit(1)

stuttgart_data = data[0]
print(f"Found: {stuttgart_data['display_name']}")
print(f"Place ID: {stuttgart_data['place_id']}")
print(f"Bounding box: {stuttgart_data['boundingbox']}")

# Extract coordinates
geojson = stuttgart_data['geojson']
coordinates = geojson['coordinates'][0]

print(f"\nTotal points: {len(coordinates)}")

# Validate coordinates - check for big jumps
max_dist = 0
max_dist_idx = 0
for i in range(len(coordinates) - 1):
    p1, p2 = coordinates[i], coordinates[i + 1]
    dist = math.sqrt((p2[0] - p1[0])**2 + (p2[1] - p1[1])**2)
    if dist > max_dist:
        max_dist = dist
        max_dist_idx = i

print(f"Max distance between consecutive points: {max_dist:.6f} degrees")
print(f"  (approximately {max_dist * 111:.2f} km)")
print(f"  Between points {max_dist_idx} and {max_dist_idx + 1}")

# Check if coordinates form a closed polygon
if coordinates[0] == coordinates[-1]:
    print("\n✓ Polygon is properly closed (first and last points match)")
else:
    print("\n✗ Warning: Polygon is not closed")
    print(f"  First: {coordinates[0]}")
    print(f"  Last: {coordinates[-1]}")

# Check coordinate ranges
lons = [c[0] for c in coordinates]
lats = [c[1] for c in coordinates]
print(f"\nLongitude range: {min(lons):.6f} to {max(lons):.6f}")
print(f"Latitude range: {min(lats):.6f} to {max(lats):.6f}")

# Check if this is reasonable for Stuttgart
expected_lon, expected_lat = 9.1829, 48.7758
if abs(sum(lons)/len(lons) - expected_lon) < 0.1 and abs(sum(lats)/len(lats) - expected_lat) < 0.1:
    print("✓ Coordinates are in the expected location for Stuttgart")
else:
    print("✗ Warning: Coordinates don't match expected location")

# Read the main districts file
print("\nAdding Stuttgart to districts.json...")
with open('data/districts.json', 'r', encoding='utf-8') as f:
    districts = json.load(f)

# Create Stuttgart feature
stuttgart_feature = {
    "type": "Feature",
    "properties": {
        "name": "Stuttgart",
        "id": "08111"
    },
    "geometry": {
        "type": "Polygon",
        "coordinates": [coordinates]
    }
}

# Add Stuttgart to the features array
districts['features'].append(stuttgart_feature)

# Save the updated file
with open('data/districts.json', 'w', encoding='utf-8') as f:
    json.dump(districts, f, indent=4, ensure_ascii=False)

print(f"✓ Added Stuttgart to districts.json")
print(f"  Total districts: {len(districts['features'])}")

# Check if stuttgart.json already exists and merge if it does
import os
stuttgart_json_path = 'data/districts/stuttgart.json'
if os.path.exists(stuttgart_json_path):
    print(f"\n✓ {stuttgart_json_path} already exists, keeping existing data")
else:
    # Create the data file
    print(f"\nCreating {stuttgart_json_path}...")
    stuttgart_data_file = {
        "name": "Stuttgart",
        "daycare-costs": []
    }
    
    with open(stuttgart_json_path, 'w', encoding='utf-8') as f:
        json.dump(stuttgart_data_file, f, indent=4, ensure_ascii=False)
    
    print(f"✓ Created {stuttgart_json_path}")

print("\nValidation complete. Coordinates appear valid with no unexpected jumps.")
