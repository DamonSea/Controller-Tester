# Build a compact, web-ready GLB of the DualSense with each moving part as its own named node.
# Source: "Playstation 5 Dualsense" by AHarmlessPotato (Sketchfab), CC BY 4.0.
import numpy as np, pickle, json, struct, io
from PIL import Image

M, geos = pickle.load(open('geos.pkl', 'rb'))
comps = pickle.load(open('comps.pkl', 'rb'))
MAT = {'meshId0': '1011', 'meshId1': '1001', 'meshId2': '1002'}
TEX = 'source/textures/'

# piece ids (per mesh) -> part name. Everything not listed stays in "body".
PARTS = {
 'meshId1': {
   25017: 'b0', 24014: 'b0',          # cross (bottom)
   26642: 'b1', 26021: 'b1',          # circle (right)
   22973: 'b2', 23124: 'b2',          # square (left)
   24685: 'b3', 25259: 'b3',          # triangle (top)
   652: 'b4', 22284: 'b5',            # L1, R1
   5355: 't6', 26087: 't7',           # L2, R2 triggers
   10470: 'b8', 22029: 'b9',          # Create, Options
   11772: 'cap0', 12095: 'cap0',      # left stick
   20805: 'cap1', 19735: 'cap1',      # right stick
   5937: 'b12', 4558: 'b12',          # d-pad up
   4281: 'b13', 5661: 'b13',          # d-pad down
   35: 'b14', 130: 'b14',             # d-pad left
   10381: 'b15', 10227: 'b15',        # d-pad right
   15442: 'b16', 17484: 'b16', 14770: 'b16', 18198: 'b16',  # PS button + logo
   15349: 'b18',                      # mute
 },
 'meshId0': {
   8104: 'b17', 8656: 'b17',          # touchpad
   5265: 'cap0', 15160: 'cap1',       # stick tops
 },
}

def texture(name, size, mode='RGB', q=82):
    im = Image.open(TEX + name).convert(mode).resize((size, size), Image.LANCZOS)
    b = io.BytesIO(); im.save(b, 'JPEG', quality=q, optimize=True); return b.getvalue()

def mr(mat, size):
    r = Image.open(TEX + f'{mat}_roughness.jpeg').convert('L').resize((size, size), Image.LANCZOS)
    m = Image.open(TEX + f'{mat}_metallic.jpeg').convert('L').resize((size, size), Image.LANCZOS)
    z = Image.new('L', (size, size), 0); im = Image.merge('RGB', (z, r, m))
    b = io.BytesIO(); im.save(b, 'JPEG', quality=80, optimize=True); return b.getvalue()

buf = bytearray(); views = []; accessors = []
def add_view(data, target=None):
    while len(buf) % 4: buf.append(0)
    off = len(buf); buf.extend(data); v = {'buffer': 0, 'byteOffset': off, 'byteLength': len(data)}
    if target: v['target'] = target
    views.append(v); return len(views) - 1
def add_acc(arr, ctype, typ, target, minmax=False):
    a = {'bufferView': add_view(arr.tobytes(), target), 'componentType': ctype, 'count': len(arr), 'type': typ}
    if minmax: a['min'] = arr.min(0).tolist(); a['max'] = arr.max(0).tolist()
    accessors.append(a); return len(accessors) - 1

images = []; textures = []; materials = []; matidx = {}
for mid in ['1011', '1001', '1002']:
    def img(data):
        images.append({'bufferView': add_view(data), 'mimeType': 'image/jpeg'}); textures.append({'source': len(images) - 1}); return len(textures) - 1
    mat = {'name': 'm' + mid, 'pbrMetallicRoughness': {'baseColorTexture': {'index': img(texture(f'{mid}_albedo.jpeg', 1024))},
           'metallicRoughnessTexture': {'index': img(mr(mid, 512))}, 'metallicFactor': 1, 'roughnessFactor': 1},
           'normalTexture': {'index': img(texture(f'{mid}_normal.png', 1024, q=85))}}
    if mid == '1011':  # light bar glow
        mat['emissiveTexture'] = {'index': img(texture('1011_emissive.jpeg', 512))}; mat['emissiveFactor'] = [1, 1, 1]
    matidx[mid] = len(materials); materials.append(mat)

# collect triangles per (part, material)
groups = {}
for gid, g in geos.items():
    tri = g['idx'].reshape(-1, 3); tc = comps[gid]; names = PARTS.get(gid, {})
    part = np.array([names.get(int(c), 'body') for c in tc])
    for pn in np.unique(part):
        groups.setdefault(pn, []).append((gid, tri[part == pn]))

meshes = []; nodes = []; children = []
for pn, lst in sorted(groups.items()):
    allpos = np.concatenate([geos[gid]['pos'][np.unique(t)] for gid, t in lst])
    lo, hi = allpos.min(0), allpos.max(0); c = (lo + hi) / 2
    if pn.startswith('cap'): pivot = np.array([c[0], c[1], 0.18])                 # sticks tilt from inside the shell
    elif pn.startswith('t'): pivot = np.array([c[0], hi[1] - 0.03, hi[2] - 0.03])   # triggers hinge at the top
    elif pn == 'body': pivot = np.zeros(3)
    else: pivot = c
    prims = []
    for gid, t in lst:
        g = geos[gid]; used = np.unique(t); remap = np.full(len(g['pos']), -1, np.int64); remap[used] = np.arange(len(used))
        P = (g['pos'][used] - pivot).astype(np.float32); N = g['nrm'][used].astype(np.float32)
        N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-8)
        UV = g['uv'][used].copy(); UV[:, 1] = 1 - UV[:, 1]; UV = UV.astype(np.float32)
        I = remap[t].reshape(-1); I = I.astype(np.uint16 if len(used) < 65536 else np.uint32)
        prims.append({'attributes': {'POSITION': add_acc(P, 5126, 'VEC3', 34962, True), 'NORMAL': add_acc(N, 5126, 'VEC3', 34962),
                      'TEXCOORD_0': add_acc(UV, 5126, 'VEC2', 34962)},
                      'indices': add_acc(I, 5123 if I.dtype == np.uint16 else 5125, 'SCALAR', 34963), 'material': matidx[MAT[gid]]})
    meshes.append({'name': pn, 'primitives': prims})
    nodes.append({'name': pn, 'mesh': len(meshes) - 1, 'translation': pivot.astype(float).tolist()}); children.append(len(nodes) - 1)
nodes.append({'name': 'DualSense', 'children': children})
gltf = {'asset': {'version': '2.0', 'generator': 'controller-tester build_glb.py',
                  'copyright': '"Playstation 5 Dualsense" by AHarmlessPotato (Sketchfab), CC BY 4.0'},
        'scene': 0, 'scenes': [{'nodes': [len(nodes) - 1]}], 'nodes': nodes, 'meshes': meshes, 'materials': materials,
        'textures': textures, 'images': images, 'samplers': [{'magFilter': 9729, 'minFilter': 9987}],
        'accessors': accessors, 'bufferViews': views, 'buffers': [{'byteLength': len(buf)}]}
for t in textures: t['sampler'] = 0
while len(buf) % 4: buf.append(0)
js = json.dumps(gltf, separators=(',', ':')).encode()
while len(js) % 4: js += b' '
out = struct.pack('<III', 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(buf)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(buf), 0x004E4942) + bytes(buf)
open('dualsense.glb', 'wb').write(out)
print('parts', sorted(groups), '\nGLB', round(len(out) / 1e6, 2), 'MB')
