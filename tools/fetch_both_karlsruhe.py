import json
import urllib.request
import urllib.parse
import time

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
            break
    
    return ordered_coords

url = "https://overpass-api.de/api/interpreter"

# Fetch ALL admin_level=6 boundaries in the Karlsruhe area
print("Fetching all admin_level=6 boundaries around Karlsruhe...")

overpass_query = """
[out:json][timeout:120];
(
  relation["admin_level"="6"](48.9,8.3,49.1,8.6);
);
out tags;
"""

try:
    data = urllib.parse.urlencode({'data': overpass_query}).encode('utf-8')
    req = urllib.request.Request(url, data=data)
    
    with urllib.request.urlopen(req, timeout=150) as response:
        result = json.loads(response.read().decode('utf-8'))
        
        if result.get('elements'):
            print(f"\nFound {len(result['elements'])} admin_level=6 relations:\n")
            
            for element in result['elements']:
                name = element.get('tags', {}).get('name', 'Unknown')
                osm_id = element.get('id', '')
                print(f"  - {name} (OSM ID: {osm_id})")
        else:
            print("No results")
            
except Exception as e:
    print(f"Error: {str(e)}")

print("\n" + "="*60)
print("Now fetching BOTH Stadt and Landkreis with explicit IDs if needed...")
print("="*60 + "\n")

time.sleep(10)

# Now fetch with full geometry
overpass_query2 = """
[out:json][timeout:120];
(
  relation["admin_level"="6"]["name"~"Karlsruhe"](48.9,8.3,49.1,8.6);
);
out geom;
"""

try:
    data = urllib.parse.urlencode({'data': overpass_query2}).encode('utf-8')
    req = urllib.request.Request(url, data=data)
    
    with urllib.request.urlopen(req, timeout=150) as response:
        result = json.loads(response.read().decode('utf-8'))
        
        if result.get('elements'):
            print(f"Found {len(result['elements'])} boundaries with geometry\n")
            
            stadt_coords = None
            landkreis_coords = None
            
            for element in result['elements']:
                tags = element.get('tags', {})
                name = tags.get('name', 'Unknown')
                
                print(f"Processing: {name}")
                
                # Extract coordinates
                ways = []
                for member in element.get('members', []):
                    if member.get('type') == 'way' and member.get('geometry'):
                        way_coords = [[node['lon'], node['lat']] for node in member['geometry']]
                        ways.append(way_coords)
                
                if ways:
                    ordered_coords = order_ways(ways)
                    
                    if ordered_coords and ordered_coords[0] != ordered_coords[-1]:
                        ordered_coords.append(ordered_coords[0])
                    
                    lons = [c[0] for c in ordered_coords]
                    lats = [c[1] for c in ordered_coords]
                    width = max(lons) - min(lons)
                    height = max(lats) - min(lats)
                    area = width * height
                    
                    print(f"  Coords: {len(ordered_coords)}, Area: {area:.6f}")
                    
                    # Determine which is which by size
                    # Landkreis should be larger, Stadt smaller
                    if 'Landkreis' in name or area > 0.05:
                        print(f"  → Identified as LANDKREIS")
                        landkreis_coords = ordered_coords
                    else:
                        print(f"  → Identified as STADT")
                        stadt_coords = ordered_coords
            
            # Update districts.json
            if stadt_coords or landkreis_coords:
                with open('../data/districts.json', 'r', encoding='utf-8') as f:
                    district_data = json.load(f)
                
                for feature in district_data['features']:
                    name = feature['properties']['name']
                    if name == 'Karlsruhe (Stadt)' and stadt_coords:
                        feature['geometry']['coordinates'] = [stadt_coords]
                        print(f"\n✓ Updated Karlsruhe (Stadt): {len(stadt_coords)} coords")
                    elif name == 'Karlsruhe (Landkreis)' and landkreis_coords:
                        feature['geometry']['coordinates'] = [landkreis_coords]
                        print(f"✓ Updated Karlsruhe (Landkreis): {len(landkreis_coords)} coords")
                
                with open('../data/districts.json', 'w', encoding='utf-8') as f:
                    json.dump(district_data, f, ensure_ascii=False, indent=2)
                
                print("\n✓ Successfully updated districts.json")
        else:
            print("No results")
            
except Exception as e:
    print(f"Error: {str(e)}")
