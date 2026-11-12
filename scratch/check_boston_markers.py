import json
markers = json.load(open('all_map_markers.json', encoding='utf-8'))
for m in markers:
    if any(k in m['name'].lower() for k in ['diamond', 'fenway', 'common', 'swan', 'boylston', 'park street']):
        print(f"{m['name']}: x={m['x']}, y={m['y']}")

