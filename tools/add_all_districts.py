import json
import urllib.request
import urllib.parse
import time
import math

# All 44 Baden-Württemberg districts
all_districts = [
    ("Stuttgart", "08111"),
    ("Böblingen", "08115"),
    ("Esslingen", "08116"),  # Already added
    ("Göppingen", "08117"),  # Already added
    ("Ludwigsburg", "08118"),
    ("Rems-Murr-Kreis", "08119"),
    ("Heilbronn (Stadt)", "08121"),
    ("Heilbronn (Landkreis)", "08125"),
    ("Hohenlohekreis", "08126"),
    ("Schwäbisch Hall", "08127"),
    ("Main-Tauber-Kreis", "08128"),
    ("Heidenheim", "08135"),
    ("Ostalbkreis", "08136"),
    ("Baden-Baden", "08211"),
    ("Karlsruhe (Stadt)", "08212"),
    ("Karlsruhe (Landkreis)", "08215"),
    ("Rastatt", "08216"),
    ("Heidelberg", "08221"),
    ("Mannheim", "08222"),
    ("Neckar-Odenwald-Kreis", "08225"),
    ("Rhein-Neckar-Kreis", "08226"),
    ("Pforzheim", "08231"),
    ("Calw", "08235"),
    ("Enzkreis", "08236"),
    ("Freudenstadt", "08237"),
    ("Freiburg im Breisgau", "08311"),
    ("Breisgau-Hochschwarzwald", "08315"),
    ("Emmendingen", "08316"),
    ("Ortenaukreis", "08317"),
    ("Rottweil", "08325"),
    ("Schwarzwald-Baar-Kreis", "08326"),
    ("Tuttlingen", "08327"),
    ("Konstanz", "08335"),
    ("Lörrach", "08336"),
    ("Waldshut", "08337"),
    ("Reutlingen", "08415"),
    ("Tübingen", "08416"),
    ("Zollernalbkreis", "08417"),
    ("Ulm", "08421"),
    ("Alb-Donau-Kreis", "08425"),
    ("Biberach", "08426"),
    ("Bodenseekreis", "08435"),
    ("Ravensburg", "08436"),
    ("Sigmaringen", "08437")
]

# Name mapping for OSM queries
name_mapping = {
    "Heilbronn (Stadt)": "Stadtkreis Heilbronn",
    "Heilbronn (Landkreis)": "Landkreis Heilbronn",
    "Karlsruhe (Stadt)": "Stadtkreis Karlsruhe",
    "Karlsruhe (Landkreis)": "Landkreis Karlsruhe",
    "Baden-Baden": "Stadtkreis Baden-Baden",
    "Freiburg im Breisgau": "Stadtkreis Freiburg im Breisgau",
    "Heidelberg": "Stadtkreis Heidelberg",
    "Mannheim": "Stadtkreis Mannheim",
    "Pforzheim": "Stadtkreis Pforzheim",
    "Stuttgart": "Stadtkreis Stuttgart",
    "Ulm": "Stadtkreis Ulm"
}

def fetch_district(name, district_id):
    """Fetch district boundary from OSM"""
    # Check if already exists
    with open('data/districts.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    existing_names = [f['properties']['name'] for f in data['features']]
    if name in existing_names:
        print(f"  ✓ {name} already exists, skipping")
        return True
    
    # Map name for OSM query
    osm_name = name_mapping.get(name, f"Landkreis {name}")
    
    print(f"\n{'='*60}")
    print(f"Fetching: {name} (OSM: {osm_name})")
    print(f"{'='*60}")
    
    time.sleep(3)  # Rate limiting
    
    overpass_query = f'''
    [out:json][timeout:60];
    area["ISO3166-2"="DE-BW"]->.bw;
    (
      relation["boundary"="administrative"]["admin_level"="6"]["name"="{osm_name}"](area.bw);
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
        
        # Verify no large jumps
        def distance(p1, p2):
            return math.sqrt((p1[0] - p2[0])**2 + (p1[1] - p2[1])**2)
        
        max_jump = 0
        max_jump_idx = -1
        for i in range(len(ordered_coords) - 1):
            jump = distance(ordered_coords[i], ordered_coords[i+1])
            if jump > max_jump:
                max_jump = jump
                max_jump_idx = i
        
        print(f"  Coordinates: {len(ordered_coords)}")
        print(f"  Closed: {ordered_coords[0] == ordered_coords[-1]}")
        print(f"  Largest jump: {max_jump:.6f}")
        
        if max_jump > 0.02:
            print(f"  ⚠ WARNING: Large jump detected at index {max_jump_idx}")
        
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

# Process all districts
print("Starting batch district fetch...")
print(f"Total districts to process: {len(all_districts)}")

successful = 0
failed = []

for name, district_id in all_districts:
    result = fetch_district(name, district_id)
    if result:
        successful += 1
    else:
        failed.append(name)

print(f"\n{'='*60}")
print(f"SUMMARY")
print(f"{'='*60}")
print(f"Successful: {successful}/{len(all_districts)}")
if failed:
    print(f"Failed: {len(failed)}")
    for name in failed:
        print(f"  - {name}")
