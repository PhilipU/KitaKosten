import json
import urllib.request
import urllib.parse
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

# Query for both Karlsruhe Stadt and Landkreis separately
queries = [
    ("Karlsruhe (Stadt)", "Stadtkreis Karlsruhe", "08212"),
    ("Karlsruhe (Landkreis)", "Landkreis Karlsruhe", "08215")
]

url = "https://overpass-api.de/api/interpreter"
results = {}

for display_name, osm_name, district_id in queries:
    print(f"\nFetching {display_name} (OSM: {osm_name})...")
    
    overpass_query = f"""
    [out:json][timeout:90];
    area["ISO3166-2"="DE-BW"];
    (
      relation["admin_level"="6"]["name"="{osm_name}"](area);
    );
    out geom;
    """
    
    try:
        data = urllib.parse.urlencode({'data': overpass_query}).encode('utf-8')
        req = urllib.request.Request(url, data=data)
        
        with urllib.request.urlopen(req, timeout=120) as response:
            result = json.loads(response.read().decode('utf-8'))
            
            if result.get('elements'):
                element = result['elements'][0]
                
                # Extract coordinates
                ways = []
                for member in element.get('members', []):
                    if member.get('type') == 'way' and member.get('geometry'):
                        way_coords = [[node['lon'], node['lat']] for node in member['geometry']]
                        ways.append(way_coords)
                
                if ways:
                    ordered_coords = order_ways(ways)
                    
                    # Ensure polygon is closed
                    if ordered_coords and ordered_coords[0] != ordered_coords[-1]:
                        ordered_coords.append(ordered_coords[0])
                    
                    # Calculate bounding box
                    lons = [c[0] for c in ordered_coords]
                    lats = [c[1] for c in ordered_coords]
                    bbox = {
                        'min_lon': min(lons),
                        'max_lon': max(lons),
                        'min_lat': min(lats),
                        'max_lat': max(lats)
                    }
                    
                    results[display_name] = {
                        'coords': ordered_coords,
                        'count': len(ordered_coords),
                        'bbox': bbox,
                        'id': district_id
                    }
                    
                    print(f"  ✓ Found: {len(ordered_coords)} coords")
                    print(f"  Bounding box: lon [{bbox['min_lon']:.4f}, {bbox['max_lon']:.4f}], lat [{bbox['min_lat']:.4f}, {bbox['max_lat']:.4f}]")
                else:
                    print(f"  ✗ No geometry")
            else:
                print(f"  ✗ No results")
    except Exception as e:
        print(f"  ✗ Error: {str(e)}")
    
    import time
    time.sleep(15)

# Compare results
print("\n" + "="*60)
print("Comparison:")
print("="*60)

if len(results) == 2:
    stadt = results.get('Karlsruhe (Stadt)')
    landkreis = results.get('Karlsruhe (Landkreis)')
    
    if stadt and landkreis:
        print(f"\nKarlsruhe (Stadt): {stadt['count']} coords")
        print(f"  Bbox: {stadt['bbox']}")
        
        print(f"\nKarlsruhe (Landkreis): {landkreis['count']} coords")
        print(f"  Bbox: {landkreis['bbox']}")
        
        if stadt['count'] == landkreis['count']:
            print("\n⚠️  WARNING: Both have the same number of coordinates!")
            if stadt['coords'][0] == landkreis['coords'][0]:
                print("⚠️  WARNING: Both have identical first coordinates - they are the SAME boundary!")
        
        # Update districts.json
        with open('../data/districts.json', 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Replace both Karlsruhe entries
        new_features = []
        replaced_stadt = False
        replaced_landkreis = False
        
        for feature in data['features']:
            name = feature['properties']['name']
            if name == 'Karlsruhe (Stadt)':
                feature['geometry']['coordinates'] = [stadt['coords']]
                replaced_stadt = True
                print(f"\n✓ Updated Karlsruhe (Stadt) in districts.json")
            elif name == 'Karlsruhe (Landkreis)':
                feature['geometry']['coordinates'] = [landkreis['coords']]
                replaced_landkreis = True
                print(f"✓ Updated Karlsruhe (Landkreis) in districts.json")
            new_features.append(feature)
        
        data['features'] = new_features
        
        with open('../data/districts.json', 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        if replaced_stadt and replaced_landkreis:
            print(f"\n✓ Successfully updated both districts in districts.json")
        else:
            print(f"\n⚠️  Warning: Some districts were not found in the file")

print("\n" + "="*60)
