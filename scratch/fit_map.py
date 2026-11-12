import json, zlib, struct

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
# 1. Sanctuary cul-de-sac (roundabout)
# ESM: x = -79047.5, y = 89586.5
# Road circle center:
sanc_pts = [(x, y) for y in range(155, 190) for x in range(495, 525) if get_g(x, y) > 150]
sanc_px = sum(p[0] for p in sanc_pts) / len(sanc_pts)
sanc_py = sum(p[1] for p in sanc_pts) / len(sanc_pts)

# 2. Red Rocket Truck Stop
# ESM: x = -69379.0, y = 80148.0
rr_pts = [(x, y) for y in range(240, 270) for x in range(585, 615) if get_g(x, y) > 150]
rr_px = sum(p[0] for p in rr_pts) / len(rr_pts)
rr_py = sum(p[1] for p in rr_pts) / len(rr_pts)

# 3. Concord crossroads / Museum of Freedom
# ESM: x = -58600.0, y = 71800.0 (Museum of Freedom: x=-58600, y=71800; Concord marker: x=-60286, y=72977)
cc_pts = [(x, y) for y in range(305, 330) for x in range(660, 685) if get_g(x, y) > 150]
cc_px = sum(p[0] for p in cc_pts) / len(cc_pts)
cc_py = sum(p[1] for p in cc_pts) / len(cc_pts)

# 4. Bunker Hill Monument
# In ESM: Bunker Hill is at x = 20610.0, y = 14214.0
# Let's check Bunker Hill monument on worldmap.png around px ~ 1300, py ~ 780
bh_pts = [(x, y) for y in range(780, 810) for x in range(1290, 1330) if get_g(x, y) > 150]
bh_px = sum(p[0] for p in bh_pts) / len(bh_pts) if bh_pts else None
bh_py = sum(p[1] for p in bh_pts) / len(bh_pts) if bh_pts else None

# 5. Boston Common bandstand / park
# ESM: x = 12705.6, y = -17196.1
# Boston common park on worldmap:
bc_pts = [(x, y) for y in range(1020, 1060) for x in range(1230, 1270) if get_g(x, y) > 150]
bc_px = sum(p[0] for p in bc_pts) / len(bc_pts) if bc_pts else None
bc_py = sum(p[1] for p in bc_pts) / len(bc_pts) if bc_pts else None

# 6. Natick Banks peninsula tip
# ESM: x = -86800.0, y = -47056.0
nb_pts = [(x, y) for y in range(1275, 1315) for x in range(435, 465) if get_g(x, y) > 150]
nb_px = sum(p[0] for p in nb_pts) / len(nb_pts)
nb_py = sum(p[1] for p in nb_pts) / len(nb_pts)

# 7. Vault 111 exterior door/cog
# ESM: x = -89272.0, y = 91369.3
# In worldmap.png, Vault 111 hill/path:
v111_pts = [(x, y) for y in range(130, 160) for x in range(415, 445) if get_g(x, y) > 150]
v111_px = sum(p[0] for p in v111_pts) / len(v111_pts) if v111_pts else None
v111_py = sum(p[1] for p in v111_pts) / len(v111_pts) if v111_pts else None

points = [
    ('Sanctuary', -79047.5, 89586.5, sanc_px, sanc_py),
    ('Red Rocket', -69379.0, 80148.0, rr_px, rr_py),
    ('Concord', -58600.0, 71800.0, cc_px, cc_py),
    ('Natick Banks', -86800.0, -47056.0, nb_px, nb_py),
]
if v111_px: points.append(('Vault 111', -89272.0, 91369.3, v111_px, v111_py))
if bh_px: points.append(('Bunker Hill', 20610.0, 14214.0, bh_px, bh_py))
if bc_px: points.append(('Boston Common', 12705.6, -17196.1, bc_px, bc_py))

print('Points collected:')
for name, gx, gy, px, py in points:
    print(f'  {name:15s}: game=({gx:9.1f}, {gy:9.1f}) -> pixel=({px:6.1f}, {py:6.1f})')

# Linear regression for X: gx = a * px + b
# Linear regression for Y: gy = c * py + d
n = len(points)
sum_px = sum(p[3] for p in points)
sum_gx = sum(p[1] for p in points)
sum_px2 = sum(p[3]**2 for p in points)
sum_px_gx = sum(p[3] * p[1] for p in points)

denom_x = n * sum_px2 - sum_px**2
a = (n * sum_px_gx - sum_px * sum_gx) / denom_x
b = (sum_gx - a * sum_px) / n

sum_py = sum(p[4] for p in points)
sum_gy = sum(p[2] for p in points)
sum_py2 = sum(p[4]**2 for p in points)
sum_py_gy = sum(p[4] * p[2] for p in points)

denom_y = n * sum_py2 - sum_py**2
c = (n * sum_py_gy - sum_py * sum_gy) / denom_y
d = (sum_gy - c * sum_py) / n

print(f'\nFit X: gx = {a:.4f} * px + {b:.2f}')
print(f'Fit Y: gy = {c:.4f} * py + {d:.2f}')

# Now map to:
# u = px / 2048.0 = (gx - WORLD_MIN_X) / WORLD_SPAN_X
# px = (gx - WORLD_MIN_X) / WORLD_SPAN_X * 2048
# gx = px * (WORLD_SPAN_X / 2048) + WORLD_MIN_X
# So a = WORLD_SPAN_X / 2048, and b = WORLD_MIN_X!
world_span_x = a * 2048.0
world_min_x = b

# For Y:
# v = py / 2048.0 = (WORLD_MAX_Y - gy) / WORLD_SPAN_Y
# py = (WORLD_MAX_Y - gy) / WORLD_SPAN_Y * 2048
# gy = WORLD_MAX_Y - py * (WORLD_SPAN_Y / 2048)
# So c = -(WORLD_SPAN_Y / 2048) => WORLD_SPAN_Y = -c * 2048
# and d = WORLD_MAX_Y!
world_span_y = -c * 2048.0
world_max_y = d

print('\n' + '='*50)
print(f'CALCULATED PROJECTION PARAMETERS:')
print(f'WORLD_MIN_X  = {world_min_x:.1f}')
print(f'WORLD_SPAN_X = {world_span_x:.1f} (span across 2048px)')
print(f'WORLD_MAX_Y  = {world_max_y:.1f}')
print(f'WORLD_SPAN_Y = {world_span_y:.1f} (span across 2048px)')
print('='*50)

# Check errors on all points
print('\nResidual errors per landmark:')
for name, gx, gy, px, py in points:
    pred_u = (gx - world_min_x) / world_span_x
    pred_v = (world_max_y - gy) / world_span_y
    pred_px = pred_u * 2048.0
    pred_py = pred_v * 2048.0
    err_x = pred_px - px
    err_y = pred_py - py
    print(f'  {name:15s}: err_px={err_x:+5.1f} px, err_py={err_y:+5.1f} px (dist = {round((err_x**2+err_y**2)**0.5, 1)} px)')

