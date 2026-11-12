import json, zlib, struct

# 1. Load worldmap.png raw RGB
with open('worldmap.png', 'rb') as f:
    f.read(8)
    idat = bytearray()
    while True:
        chunk = f.read(8)
        if not chunk: break
        l, t = struct.unpack('>I4s', chunk)
        d = f.read(l)
        f.read(4)
        if t == b'IDAT': idat.extend(d)
        elif t == b'IEND': break

raw = zlib.decompress(idat)
w, h = 2048, 2048
stride = 1 + w * 3

def get_g(x, y):
    if 0 <= x < w and 0 <= y < h:
        return raw[y*stride + 1 + x*3 + 1]
    return 0

# Let's inspect landmarks:
# 1. Sanctuary cul-de-sac
# In user screenshot, Sanctuary cul-de-sac center in worldmap.png:
# Let's search min/max of the cul-de-sac ring around x: 490..530, y: 155..195
ring_pixels = []
for y in range(150, 200):
    for x in range(490, 530):
        if get_g(x, y) > 150: # bright road
            ring_pixels.append((x, y))

if ring_pixels:
    sanc_px = sum(p[0] for p in ring_pixels) / len(ring_pixels)
    sanc_py = sum(p[1] for p in ring_pixels) / len(ring_pixels)
    print(f'Sanctuary cul-de-sac center: Px={sanc_px:.1f}, Py={sanc_py:.1f}')

# 2. Red Rocket Truck Stop
# Red rocket coords: x = -69379, y = 80148
# Let's inspect x: 570..610, y: 230..270 for the road junction / building
rr_pixels = []
for y in range(235, 275):
    for x in range(580, 620):
        if get_g(x, y) > 150:
            rr_pixels.append((x, y))
if rr_pixels:
    rr_px = sum(p[0] for p in rr_pixels) / len(rr_pixels)
    rr_py = sum(p[1] for p in rr_pixels) / len(rr_pixels)
    print(f'Red Rocket road/building: Px={rr_px:.1f}, Py={rr_py:.1f}')

# 3. Concord crossroads
# Concord coords: x = -60286, y = 72977
# Let's find Concord crossroads around x: 650..690, y: 300..340
cc_pixels = []
for y in range(305, 335):
    for x in range(655, 685):
        if get_g(x, y) > 150:
            cc_pixels.append((x, y))
if cc_pixels:
    cc_px = sum(p[0] for p in cc_pixels) / len(cc_pixels)
    cc_py = sum(p[1] for p in cc_pixels) / len(cc_pixels)
    print(f'Concord crossroads: Px={cc_px:.1f}, Py={cc_py:.1f}')

# 4. Diamond City home plate (Fenway Park)
# DC coords: x = 1373.4, y = 410.8
# The home plate apex:
# In our earlier ASCII scan:
# y = 938..945, x = 1140..1150
# Let's find the exact apex of the diamond
dc_apex = []
for y in range(930, 955):
    for x in range(1135, 1155):
        if get_g(x, y) > 150:
            dc_apex.append((x, y))
if dc_apex:
    dc_px = sum(p[0] for p in dc_apex) / len(dc_apex)
    dc_py = sum(p[1] for p in dc_apex) / len(dc_apex)
    print(f'Diamond City field/apex: Px={dc_px:.1f}, Py={dc_py:.1f}')

