with open('scratch_.abc', 'rb') as f:
    abc = f.read()

# Let's search for strings in abc
import re
pos = 0
for m in re.finditer(b'Project', abc):
    idx = m.start()
    print('Project at', idx)
    # print surrounding bytes
    print('  context:', abc[max(0, idx-40) : min(len(abc), idx+60)])

for m in re.finditer(b'WorldMapNWCorner', abc):
    idx = m.start()
    print('WorldMapNWCorner at', idx)
    print('  context:', abc[max(0, idx-40) : min(len(abc), idx+60)])

