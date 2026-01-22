import json
import urllib.request
import urllib.parse
import time
import math

# Failed districts with corrected OSM names
failed_districts = [
    ("Stuttgart", "08111", "Stuttgart"),  # Try without "Stadtkreis"
    ("Rems-Murr-Kreis", "08119", "Rems-Murr-Kreis"),
    ("Heilbronn (Stadt)", "08121", "Heilbronn"),
    ("Hohenlohekreis", "08126", "Hohenlohekreis"),
    ("Main-Tauber-Kreis", "08128", "Main-Tauber-Kreis"),
    ("Ostalbkreis", "08136", "Ostalbkreis"),
    ("Baden-Baden", "08211", "Baden-Baden"),
    ("Karlsruhe (Stadt)", "08212", "Karlsruhe"),
    ("Heidelberg", "08221", "Heidelberg"),
    ("Mannheim", "08222", "Mannheim"),
    ("Neckar-Odenwald-Kreis", "08225", "Neckar-Odenwald-Kreis"),
    ("Rhein-Neckar-Kreis", "08226", "Rhein-Neckar-Kreis"),
    ("Pforzheim", "08231", "Pforzheim"),
    ("Enzkreis", "08236", "Enzkreis"),
    ("Freiburg im Breisgau", "08311", "Freiburg im Breisgau"),
    ("Breisgau-Hochschwarzwald", "08315", "Breisgau-Hochschwarzwald"),
    ("Ortenaukreis", "08317", "Ortenaukreis"),
    ("Schwarzwald-Baar-Kreis", "08326", "Schwarzwald-Baar-Kreis"),
    ("Konstanz", "08335", "Konstanz"),
    ("Zollernalbkreis", "08417", "Zollernalbkreis"),
    ("Ulm", "08421", "Ulm"),
    ("Alb-Donau-Kreis", "08425", "Alb-Donau-Kreis"),
    ("Bodenseekreis", "08435", "Bodenseekreis")
]

def fetch_district(name, district_id, osm_search_name):
    """Fetch district boundary from OSM"""
    with open('data/districts.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    existing_names = [f['properties']['name'] for f in data['features']]
    if name in existing_names:
        print(f"  ✓ {name} already exists, skipping")
        return True
    
    print(f"\n{'='*60}")
    print(f"Fetching: {name} (search: {osm_search_name})")
    print(f"{'='*60}")
    
    time.sleep(5)  # Longer rate limiting
    
    # Use regex search to be more flexible
    overpass_query = f'''
    [out:json][timeout:60];
    area["ISO3166-2"="DE-BW"]->.bw;
    (
      relation["boundary"="administrative"]["admin_level"="6"]["name"~"{osm_search_name}",i](area.bw);
    );
    out geom;
    '''
    
    overpass_url = "https://overpass-api.de/api/interpreter"
    params = {'data': overpass_query}
    data_encoded = urllib.parse.urlencode(params).encode('utf-8')
    
    try:
        with urllib.request.urlopen(overpass_url, data=data_encoded, timeout=90) as response:
            osm_data = json.loads(response.read().decode('utf-8'))
        
        if not osm_data.get('elements'):
            print(f"  ✗ No results found")
            return False
        
        element = osm_data['elements'][0]
        print(f"  Found: {element.get('tags', {}).get('name')}")
        
        # Collect outer ways
        ways = []
        for member in element.get('members', []):
            if member.get('role') == 'outer' and member.get('type') == 'way':
                way_coords = []
                for node in member.get('geometry', []):
                    way_coords.append([node['lon'], node['lat']])
                if way_coords:
                    ways.append(way_coords)
        
        print(f"  Found {len(ways)} outer way segments")
        
        if not ways:
            print(f"  ✗ No way segments found")
            return False
        
        # Connect ways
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
                print(f"  ⚠ Could not connect remaining {len(remaining_ways)} ways")
                break
        
        # Close polygon
        if ordered_coords[0] != ordered_coords[-1]:
            ordered_coords.append(ordered_coords[0])
        
        # Verify
        def distance(p1, p2):
            return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)
        
        max_jump = max(distance(ordered_coords[i], ordered_coords[i+1]) 
                      for i in range(len(ordered_coords) - 1))
        
        print(f"  Coordinates: {len(ordered_coords)}")
        print(f"  Closed: {ordered_coords[0] == ordered_coords[-1]}")
        print(f"  Largest jump: {max_jump:.6f}")
        
        if max_jump > 0.02:
            print(f"  ⚠ WARNING: Large jump detected")
        
        # Add to data
        new_feature = {
            'type': 'Feature',
            'properties': {
                'name': name,
                'id': district_id
            },
            'geometry': {
                'type': 'Polygon',
                'coordinates': [ordered_coords]
            }
        }
        
        data['features'].append(new_feature)
        
        # Save
        with open('data/districts.json', 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"  ✓ Added successfully! Total districts: {len(data['features'])}")
        return True
        
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False

# Process failed districts
print("Retrying failed districts...")

successful = 0
still_failed = []

for name, district_id, osm_name in failed_districts:
    result = fetch_district(name, district_id, osm_name)
    if result:
        successful += 1
    else:
        still_failed.append(name)

print(f"\n{'='*60}")
print(f"SUMMARY")
print(f"{'='*60}")
print(f"Successful: {successful}/{len(failed_districts)}")
if still_failed:
    print(f"Still failed: {len(still_failed)}")
    for name in still_failed:
        print(f"  - {name}")
