import struct, zlib

def scan_esm(esm_path, target_types):
    with open(esm_path, 'rb') as f:
        data = f.read()
    pos = 0
    results = []
    # Quick scan for GRUP or records
    # Actually let's parse top-level TES4 + GRUPs properly
    def walk(start, end):
        p = start
        while p + 24 <= end:
            rtype = data[p:p+4]
            if rtype == b'GRUP':
                gsize = struct.unpack_from('<I', data, p+4)[0]
                label = data[p+8:p+12]
                gtype = struct.unpack_from('<I', data, p+12)[0]
                # Only recurse into top-level GRUPs of interest or all if gtype != 0
                if gtype == 0:
                    if label in target_types:
                        walk(p+24, p+gsize)
                else:
                    walk(p+24, p+gsize)
                p += gsize
            else:
                dlen, flags, formid = struct.unpack_from('<III', data, p+4)
                if rtype in target_types:
                    rec = data[p+24 : p+24+dlen]
                    if flags & 0x00040000:
                        try:
                            rec = zlib.decompress(rec[4:])
                        except Exception:
                            rec = b''
                    # parse subrecords for EDID, FULL, DESC
                    edid = None
                    full = None
                    desc = None
                    sp = 0
                    while sp + 6 <= len(rec):
                        st = rec[sp:sp+4]
                        sl = struct.unpack_from('<H', rec, sp+4)[0]
                        sd = rec[sp+6:sp+6+sl]
                        if st == b'EDID':
                            edid = sd.rstrip(b'\x00').decode('utf-8', errors='replace')
                        elif st == b'FULL' and sl > 4:
                            # note: Fallout 4 uses localized strings if >0? No, FULL can be 4-byte lstring ID
                            pass
                        sp += 6 + sl
                    results.append((rtype.decode(), formid, edid))
                p += 24 + dlen

    # skip TES4 header
    tes4_len = struct.unpack_from('<I', data, 4)[0]
    walk(24 + tes4_len, len(data))
    return results

esm = r'C:\Program Files (x86)\Steam\steamapps\common\Fallout 4\Data\Fallout4.esm'
recs = scan_esm(esm, {b'AVIF', b'PERK'})
print('--- AVIF matching Affinity ---')
for rt, fid, edid in recs:
    if rt == 'AVIF' and edid and 'affinit' in edid.lower():
        print(f'0x{fid:08X} {edid}')

print('--- PERK matching Companion/CA/UnitedWeStand/GiftOfGab/etc ---')
kws = ['companion', 'unitedwestand', 'giftofgab', 'closetometal', 'isodoped', 'triggerrush', 'killshot', 'knowyourenemy', 'combatmedic', 'berserk', 'cloak', 'shieldharmonics', 'robotsympathy', 'ca_']
for rt, fid, edid in recs:
    if rt == 'PERK' and edid and any(k in edid.lower() for k in kws):
        print(f'0x{fid:08X} {edid}')

