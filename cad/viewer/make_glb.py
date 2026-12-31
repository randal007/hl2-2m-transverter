"""Turns the CAD tool's built model (model.export to a .json) into docs/model.glb for the 3D viewer.
python3 make_glb.py model.json ../../docs/model.glb"""
import base64, collections, json, struct, sys
import numpy as np

src, out = sys.argv[1:3]
d = json.load(open(src))
buf, views, accs, mats, meshes, nodes = bytearray(), [], [], [], [], []


def view(raw, target, stride=None):
    while len(buf) % 4: buf.append(0)
    views.append({'buffer': 0, 'byteOffset': len(buf), 'byteLength': len(raw), 'target': target, **({'byteStride': stride} if stride else {})})
    buf.extend(raw); return len(views) - 1


METAL = {'6063-T5': (.75, .42), '6061-T6': (.75, .42), '304 stainless': (1, .28), 'Chromed steel': (1, .18), 'Nickel-plated brass': (1, .28),
         '360 brass': (1, .25), 'Enamelled copper': (.9, .3), 'C110 copper': (1, .3), 'Copper': (1, .35), 'Tinned copper braid': (.8, .5),
         'Aluminum can': (.3, .4), 'Rubber': (0, .95), 'FR-4': (0, .55)}
seen = {}


def material(col, kind):
    m, r = METAL.get(kind, (0, .5))
    if col in ('#dcb13c', '#d9b64a'): m, r = 1, .3                         # gold plate and brass
    if kind.startswith('6063') and int(col[1:3], 16) < 0x60: m, r = .45, .55  # black anodised
    k = (col, m, r)
    if k not in seen:
        lin = [(c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(col[i:i + 2], 16) / 255 for i in (1, 3, 5))]
        seen[k] = len(mats); mats.append({'name': f'{kind} {col}', 'pbrMetallicRoughness': {'baseColorFactor': [*map(lambda x: round(x, 4), lin), 1], 'metallicFactor': m, 'roughnessFactor': r}})
    return seen[k]


made, off = {}, {}
for b in d['bodies']:
    key = (b['shape'], b['color'], b['material'])
    if key not in made:
        s = d['shapes'][b['shape']]
        P = np.frombuffer(base64.b64decode(s['positions']), '<f4').reshape(-1, 3)
        N = np.frombuffer(base64.b64decode(s['normals']), '<f4').reshape(-1, 3)
        I = np.frombuffer(base64.b64decode(s['indices']), '<u4')
        lo, hi = P.min(0), P.max(0); c, h = (lo + hi) / 2, float((hi - lo).max() / 2) or 1.0
        q = np.zeros((len(P), 4), '<i2'); q[:, :3] = np.round((P - c) / h * 32767)
        n = np.zeros((len(P), 4), 'i1'); n[:, :3] = np.round(np.clip(N, -1, 1) * 127)
        accs.append({'bufferView': view(q.tobytes(), 34962, 8), 'componentType': 5122, 'normalized': True, 'count': len(P), 'type': 'VEC3', 'min': [int(x) for x in q[:, :3].min(0)], 'max': [int(x) for x in q[:, :3].max(0)]})
        accs.append({'bufferView': view(n.tobytes(), 34962, 4), 'componentType': 5120, 'normalized': True, 'count': len(P), 'type': 'VEC3'})
        ap, an = len(accs) - 2, len(accs) - 1
        by = collections.defaultdict(list)
        for f in s['faces']: by[f.get('color') or b['color']].append(I[3 * f['first']:3 * (f['first'] + f['count'])])
        assert sum(len(x) for v in by.values() for x in v) == len(I), b['file']
        prims, wide = [], len(P) > 65535
        for col, parts in by.items():
            ix = np.concatenate(parts).astype('<u4' if wide else '<u2')
            accs.append({'bufferView': view(ix.tobytes(), 34963), 'componentType': 5125 if wide else 5123, 'count': len(ix), 'type': 'SCALAR'})
            prims.append({'attributes': {'POSITION': ap, 'NORMAL': an}, 'indices': len(accs) - 1, 'material': material(col, b['material'])})
        made[key] = len(meshes); off[key] = (c, h); meshes.append({'primitives': prims})
    c, h = off[key]
    M = np.array(b['matrix'], float).reshape(4, 4).T
    D = np.diag([h, h, h, 1.0]); D[:3, 3] = c
    nodes.append({'name': b['path'][-1], 'mesh': made[key], 'matrix': [round(float(x), 6) for x in (M @ D).T.flatten()], 'extras': {'file': b['file'].split('.')[0]}})
nodes.append({'name': '2M transverter', 'children': list(range(len(nodes))), 'rotation': [-.70710678, 0, 0, .70710678]})  # CAD is Z up, glTF is Y up
g = {'asset': {'version': '2.0', 'generator': 'cad/viewer/make_glb.py'}, 'extensionsUsed': ['KHR_mesh_quantization'], 'extensionsRequired': ['KHR_mesh_quantization'],
     'scene': 0, 'scenes': [{'nodes': [len(nodes) - 1]}], 'nodes': nodes, 'meshes': meshes, 'materials': mats, 'accessors': accs, 'bufferViews': views, 'buffers': [{'byteLength': len(buf)}]}
while len(buf) % 4: buf.append(0)
g['buffers'][0]['byteLength'] = len(buf)
j = json.dumps(g, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
open(out, 'wb').write(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(buf)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(buf), 0x004E4942) + buf)
print(len(nodes) - 1, 'parts', len(meshes), 'shapes', len(mats), 'materials')
