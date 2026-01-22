import json
import urllib.request
import urllib.parse
import time
import math

# List of missing districts
missing_districts = [
    {"name": "Stuttgart", "id": "08111"},
    {"name": "Main-Tauber-Kreis", "id": "08128"},
    {"name": "Freiburg im Breisgau", "id": "08311"},
    {"name": "Schwarzwald-Baar-Kreis", "id": "08326"},
    {"name": "Alb-Donau-Kreis", "id": "08425"}
]

# Name variations to try for OSM queries
name_variations = {
    "Stuttgart": ["Stadtkreis Stuttgart", "Stuttgart"],
    "Main-Tauber-Kreis": ["Main-Tauber-Kreis", "Landkreis Main-Tauber-Kreis"],
    "Freiburg im Breisgau": ["Stadtkreis Freiburg im Breisgau", "Freiburg im Breisgau", "Freiburg"],
    "Schwarzwald-Baar-Kreis": ["Schwarzwald-Baar-Kreis", "Landkreis Schwarzwald-Baar-Kreis"],
    "Alb-Donau-Kreis": ["Alb-Donau-Kreis", "Landkreis Alb-Donau-Kreis"]
}

def fetch_district_boundary(district_name):
    """Fetch district boundary from OpenStreetMap with multiple name variations"""
    variations = name_variations.get(district_name, [district_name])
    
    for variation in variations:
        print(f"  Trying '{variation}'...")
        
        overpass_query = f"""
        [out:json][timeout:90];
        area["ISO3166-2"="DE-BW"];
        (
          relation["admin_level"="6"]["name"="{variation}"](area);
        );
        out geom;
        """
        
        url = "https://overpass-api.de/api/interpreter"
        data = urllib.parse.urlencode({'data': overpass_query}).encode('utf-8')
        
        try:
            req = urllib.request.Request(url, data=data)
            with urllib.request.urlopen(req, timeout=120) as response:
                result = json.loads(response.read().decode('utf-8'))
                
                if result.get('elements'):
                    element = result['elements'][0]
                    print(f"  ✓ Found with '{variation}'")
                    return element
                else:
                    print(f"  ✗ No results with '{variation}'")
        except urllib.error.HTTPError as e:
            print(f"  ✗ HTTP Error {e.code} with '{variation}'")
        except Exception as e:
            print(f"  ✗ Error with '{variation}': {str(e)}")
        
        # Wait between variations
        time.sleep(5)
    
    return None

def order_ways(ways):
    """Order way segments into a continuous polygon"""
    if not ways:
        return []
    
    ordered_coords = ways[0][:]
    remaining_ways = ways[1:]
    
    while remaining_ways:
        last_point = ordered_coords[-1]
        found = False
        
        for i, way in enumerate(remaining_ways):
            if way[0] == last_point:
                ordered_coords.extend(way[1:])
                remaining_ways.pop(i)
                found = True
                break
            elif way[-1] == last_point:
                way.reverse()
                ordered_coords.extend(way[1:])
                remaining_ways.pop(i)
                found = True
                break
        
        if not found:
            print(f"  Warning: Could not connect all segments, {len(remaining_ways)} remaining")
            break
    
    return ordered_coords

def calculate_distance(coord1, coord2):
    """Calculate distance between two coordinates"""
    lon1, lat1 = coord1
    lon2, lat2 = coord2
    return math.sqrt((lon2 - lon1)**2 + (lat2 - lat1)**2)

def verify_coordinates(coords, district_name):
    """Verify coordinate integrity"""
    if not coords:
        return False
    
    # Check if polygon is closed
    if coords[0] != coords[-1]:
        print(f"  Warning: Polygon not closed for {district_name}")
        return False
    
    # Check for large jumps
    max_jump = 0
    max_jump_index = -1
    for i in range(len(coords) - 1):
        distance = calculate_distance(coords[i], coords[i + 1])
        if distance > max_jump:
            max_jump = distance
            max_jump_index = i
    
    if max_jump > 0.05:
        print(f"  Warning: Large jump detected: {max_jump:.6f} at index {max_jump_index}")
        print(f"    From: {coords[max_jump_index]}")
        print(f"    To:   {coords[max_jump_index + 1]}")
        return False
    
    print(f"  ✓ Verified: {len(coords)} coords, max jump: {max_jump:.6f}")
    return True

# Load existing districts
with open('../data/districts.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print(f"Current districts: {len(data['features'])}")
print(f"\nAttempting to fetch {len(missing_districts)} missing districts...\n")

successful = 0
failed = []

for district in missing_districts:
    print(f"Fetching {district['name']} (ID: {district['id']})...")
    
    element = fetch_district_boundary(district['name'])
    
    if element:
        # Extract coordinates from members
        ways = []
        for member in element.get('members', []):
            if member.get('type') == 'way' and member.get('geometry'):
                way_coords = [[node['lon'], node['lat']] for node in member['geometry']]
                ways.append(way_coords)
        
        if ways:
            # Order the way segments
            ordered_coords = order_ways(ways)
            
            # Ensure polygon is closed
            if ordered_coords and ordered_coords[0] != ordered_coords[-1]:
                ordered_coords.append(ordered_coords[0])
            
            # Verify coordinates
            if verify_coordinates(ordered_coords, district['name']):
                # Create GeoJSON feature
                feature = {
                    "type": "Feature",
                    "properties": {
                        "name": district['name'],
                        "id": district['id']
                    },
                    "geometry": {
                        "type": "Polygon",
                        "coordinates": [ordered_coords]
                    }
                }
                
                data['features'].append(feature)
                successful += 1
                print(f"✓ Successfully added {district['name']}\n")
            else:
                print(f"✗ Failed verification for {district['name']}\n")
                failed.append(district['name'])
        else:
            print(f"✗ No geometry found for {district['name']}\n")
            failed.append(district['name'])
    else:
        print(f"✗ Could not fetch {district['name']}\n")
        failed.append(district['name'])
    
    # Long delay between districts to avoid rate limiting
    if district != missing_districts[-1]:
        print("Waiting 20 seconds before next request...\n")
        time.sleep(20)

# Save updated data
with open('../data/districts.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

print(f"\n{'='*60}")
print(f"Results:")
print(f"  Successfully added: {successful}/{len(missing_districts)}")
print(f"  Total districts: {len(data['features'])}")
if failed:
    print(f"  Failed: {', '.join(failed)}")
print(f"{'='*60}")
