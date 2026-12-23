# T-516: lectura (solo lectura) de huesos/skins/animaciones de un glb. Uso: python -I T516_glb_bones.py <glb>
import json, struct, sys
p = sys.argv[1]
with open(p, 'rb') as f:
    f.read(12)
    ln, ty = struct.unpack('<II', f.read(8))
    j = json.loads(f.read(ln))
nodes = j['nodes']
parent = {}
for i, n in enumerate(nodes):
    for c in n.get('children', []):
        parent[c] = i
print('FILE', p)
print('nodes', len(nodes), 'skins', len(j.get('skins', [])), 'meshes', len(j.get('meshes', [])), 'anims', len(j.get('animations', [])))
for si, s in enumerate(j.get('skins', [])):
    print('SKIN', si, s.get('name'), 'joints', len(s['joints']))
joints = set()
for s in j.get('skins', []):
    joints.update(s['joints'])
print('BONES (idx name parent children local_t)')
for i in sorted(joints):
    n = nodes[i]
    par = nodes[parent[i]]['name'] if i in parent else None
    print(i, n['name'], '<-', par, 'ch=', [nodes[c]['name'] for c in n.get('children', [])], 't=', [round(x, 4) for x in n.get('translation', [0, 0, 0])])
print('NON-JOINT NODES')
for i, n in enumerate(nodes):
    if i not in joints:
        print(i, n['name'], 'mesh' if 'mesh' in n else '', 'skin' if 'skin' in n else '')
print('ANIMS')
for a in j.get('animations', []):
    tg = {}
    for ch in a['channels']:
        nm = nodes[ch['target']['node']]['name']
        tg.setdefault(nm, set()).add(ch['target']['path'])
    print(a['name'], 'chans', len(a['channels']), 'bones animated', len(tg))
# joint weights used per mesh primitive
print('MESHES')
for mi, m in enumerate(j.get('meshes', [])):
    for pr in m['primitives']:
        print(mi, m.get('name'), 'JOINTS_0' in pr['attributes'], 'WEIGHTS_0' in pr['attributes'])
