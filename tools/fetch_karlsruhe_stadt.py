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
            print(f"  Warning: Could not connect all segments, {len(remaining_ways)} remaining")
            break
    
    return ordered_coords

url = "https://overpass-api.de/api/interpreter"

# Try to fetch Stadt with regex and boundary box
print("Fetching Karlsruhe Stadt...")

overpass_query = """
[out:json][timeout:120];
(
  relation["admin_level"="6"]["name"~"^Karlsruhe$|^Stadtkreis Karlsruhe$"](48.95,8.32,49.05,8.52);
);
out geom;
"""

try:
    data = urllib.parse.urlencode({'data': overpass_query}).encode('utf-8')
    req = urllib.request.Request(url, data=data)
    
    with urllib.request.urlopen(req, timeout=150) as response:
        result = json.loads(response.read().decode('utf-8'))
        
        if result.get('elements'):
            print(f"Found {len(result['elements'])} result(s)")
            
            for element in result['elements']:
                name = element.get('tags', {}).get('name', 'Unknown')
                admin_level = element.get('tags', {}).get('admin_level', '')
                
                print(f"\nElement: {name} (admin_level={admin_level})")
                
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
                    
                    print(f"  Coordinates: {len(ordered_coords)}")
                    print(f"  First: {ordered_coords[0]}")
                    
                    # Check if this is the Stadt (smaller area)
                    lons = [c[0] for c in ordered_coords]
                    lats = [c[1] for c in ordered_coords]
                    width = max(lons) - min(lons)
                    height = max(lats) - min(lats)
                    
                    print(f"  Size: {width:.4f}° x {height:.4f}°")
                    
                    # Stadt should be smaller than Landkreis
                    if width < 0.25 and height < 0.15:  # Stadt is typically smaller
                        print("  → This appears to be Karlsruhe Stadt (smaller area)")
                        
                        # Load and update
                        with open('../data/districts.json', 'r', encoding='utf-8') as f:
                            district_data = json.load(f)
                        
                        for feature in district_data['features']:
                            if feature['properties']['name'] == 'Karlsruhe (Stadt)':
                                feature['geometry']['coordinates'] = [ordered_coords]
                                print("  ✓ Updated Karlsruhe (Stadt) in districts.json")
                                break
                        
                        with open('../data/districts.json', 'w', encoding='utf-8') as f:
                            json.dump(district_data, f, ensure_ascii=False, indent=2)
                        
                        print("\n✓ Successfully updated Karlsruhe (Stadt)")
        else:
            print("  ✗ No results")
            
except Exception as e:
    print(f"  ✗ Error: {str(e)}")
