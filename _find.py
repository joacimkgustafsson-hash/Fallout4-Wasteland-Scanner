with open('pipboy_radar.py', 'r', encoding='utf-8') as f:
    for i, line in enumerate(f):
        if 'function drawPipboyMap' in line:
            print(f'{i+1}: {line.strip()}')
