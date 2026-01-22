import json
import urllib.request
import urllib.parse
import time
import math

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

# Try different query approaches
queries = [
    # Try with just the name, no area restriction
    """
    [out:json][timeout:120];
    (
      relation["admin_level"="6"]["name"="Schwarzwald-Baar-Kreis"];
    );
    out geom;
    """,
    # Try with bounding box around the expected location
    """
    [out:json][timeout:120];
    (
      relation["admin_level"="6"]["name"~"Schwarzwald.*Baar"](47.8,8.1,48.2,8.7);
    );
    out geom;
    """,
    # Try simplified output without full geometry
    """
    [out:json][timeout:120];
    area["ISO3166-2"="DE-BW"];
    (
      relation["admin_level"="6"]["name"~"Schwarzwald"](area);
    );
    out geom;
    """
]

url = "https://overpass-api.de/api/interpreter"

for i, query in enumerate(queries, 1):
    print(f"Attempt {i}/3: Fetching Schwarzwald-Baar-Kreis...")
    
    try:
        data = urllib.parse.urlencode({'data': query}).encode('utf-8')
        req = urllib.request.Request(url, data=data)
        
        with urllib.request.urlopen(req, timeout=150) as response:
            result = json.loads(response.read().decode('utf-8'))
            
            if result.get('elements'):
                # Find the right element
                for element in result['elements']:
                    name = element.get('tags', {}).get('name', '')
                    if 'Schwarzwald' in name and 'Baar' in name:
                        print(f"  ✓ Found: {name}")
                        
                        # Extract coordinates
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
                            
                            # Calculate max jump
                            max_jump = 0
                            for j in range(len(ordered_coords) - 1):
                                distance = calculate_distance(ordered_coords[j], ordered_coords[j + 1])
                                if distance > max_jump:
                                    max_jump = distance
                            
                            print(f"  ✓ Verified: {len(ordered_coords)} coords, max jump: {max_jump:.6f}")
                            
                            # Load existing districts
                            with open('../data/districts.json', 'r', encoding='utf-8') as f:
                                data = json.load(f)
                            
                            # Create GeoJSON feature
                            feature = {
                                "type": "Feature",
                                "properties": {
                                    "name": "Schwarzwald-Baar-Kreis",
                                    "id": "08326"
                                },
                                "geometry": {
                                    "type": "Polygon",
                                    "coordinates": [ordered_coords]
                                }
                            }
                            
                            data['features'].append(feature)
                            
                            # Save
                            with open('../data/districts.json', 'w', encoding='utf-8') as f:
                                json.dump(data, f, ensure_ascii=False, indent=2)
                            
                            print(f"✓ Successfully added Schwarzwald-Baar-Kreis")
                            print(f"Total districts: {len(data['features'])}")
                            exit(0)
                
                print(f"  ✗ No matching results in response")
            else:
                print(f"  ✗ No results")
    
    except urllib.error.HTTPError as e:
        print(f"  ✗ HTTP Error {e.code}")
    except Exception as e:
        print(f"  ✗ Error: {str(e)}")
    
    if i < len(queries):
        print("  Waiting 25 seconds before next attempt...\n")
        time.sleep(25)

print("\n✗ All attempts failed for Schwarzwald-Baar-Kreis")
