import json
import urllib.request
import urllib.parse
import time
import math

# Last 9 failed districts
remaining = [
    ("Stuttgart", "08111", "Stuttgart"),
    ("Main-Tauber-Kreis", "08128", "Main-Tauber-Kreis"),
    ("Baden-Baden", "08211", "Baden-Baden"),
    ("Neckar-Odenwald-Kreis", "08225", "Neckar-Odenwald-Kreis"),
    ("Pforzheim", "08231", "Pforzheim"),
    ("Freiburg im Breisgau", "08311", "Freiburg im Breisgau"),
    ("Ortenaukreis", "08317", "Ortenaukreis"),
    ("Schwarzwald-Baar-Kreis", "08326", "Schwarzwald-Baar-Kreis"),
    ("Alb-Donau-Kreis", "08425", "Alb-Donau-Kreis")
]

def fetch_district(name, district_id, osm_search_name):
    with open('data/districts.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    existing_names = [f['properties']['name'] for f in data['features']]
    if name in existing_names:
        print(f"  ✓ {name} already exists")
        return True
    
    print(f"\nFetching: {name}")
    time.sleep(10)  # Long delay
    
    overpass_query = f'''
    [out:json][timeout:60];
    area["ISO3166-2"="DE-BW"]->.bw;
    (
      relation["boundary"="administrative"]["admin_level"="6"]["name"~"{osm_search_name}",i](area.bw);
    );
    out geom;
    '''
    
    try:
        params = {'data': overpass_query}
        data_encoded = urllib.parse.urlencode(params).encode('utf-8')
        with urllib.request.urlopen("https://overpass-api.de/api/interpreter", data=data_encoded, timeout=90) as response:
            osm_data = json.loads(response.read().decode('utf-8'))
        
        if not osm_data.get('elements'):
            print(f"  ✗ No results")
            return False
        
        element = osm_data['elements'][0]
        
        ways = []
        for member in element.get('members', []):
            if member.get('role') == 'outer' and member.get('type') == 'way':
                way_coords = [[node['lon'], node['lat']] for node in member.get('geometry', [])]
                if way_coords:
                    ways.append(way_coords)
        
        if not ways:
            return False
        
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
        
        if ordered_coords[0] != ordered_coords[-1]:
            ordered_coords.append(ordered_coords[0])
        
        data['features'].append({
            'type': 'Feature',
            'properties': {'name': name, 'id': district_id},
            'geometry': {'type': 'Polygon', 'coordinates': [ordered_coords]}
        })
        
        with open('data/districts.json', 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        
        print(f"  ✓ Added! ({len(ordered_coords)} coords, total: {len(data['features'])})")
        return True
        
    except Exception as e:
        print(f"  ✗ {e}")
        return False

print("Final retry with long delays...")
successful = sum(fetch_district(n, i, o) for n, i, o in remaining)
print(f"\nFinal: {successful}/{len(remaining)} added")
