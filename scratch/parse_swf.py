import zlib, struct
data = open('Pipboy_MapPage.swf', 'rb').read()
if data[:3] == b'CWS':
    data = b'FWS' + data[3:8] + zlib.decompress(data[8:])

nbits = data[8] >> 3
rect_bytes = (5 + 4 * nbits + 7) // 8
pos = 8 + rect_bytes + 4
abc_blocks = []
while pos < len(data):
    tag_header = struct.unpack_from('<H', data, pos)[0]
    pos += 2
    tag_type = tag_header >> 6
    tag_len = tag_header & 0x3F
    if tag_len == 0x3F:
        tag_len = struct.unpack_from('<I', data, pos)[0]
        pos += 4
    if tag_type in (72, 82):
        flags = struct.unpack_from('<I', data, pos)[0]
        name_end = data.find(b'\x00', pos + 4)
        name = data[pos+4:name_end].decode('utf-8', errors='ignore')
        abc_data = data[name_end+1 : pos+tag_len]
        abc_blocks.append((name, abc_data))
        print(f'DoABC tag: name="{name}", len={len(abc_data)}')
        with open(f'scratch_{name}.abc', 'wb') as f:
            f.write(abc_data)
    pos += tag_len

