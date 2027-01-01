"""Read GLB 2.0 metadata without loading a scene, resolving URIs or decoding buffers."""
import argparse
import json
import math
from pathlib import Path
import struct


def check(ok, message):
    if not ok:
        raise ValueError(message)


def number(n, minimum=0):
    check(type(n) is int and minimum <= n <= 0xffffffff, 'invalid unsigned integer')
    return n


def item(items, index):
    check(number(index) < len(items), 'index out of range')
    return items[index]


def objects(data, key, required=False):
    rows = data.get(key, [])
    check(isinstance(rows, list) and all(isinstance(x, dict) for x in rows), 'invalid ' + key)
    check(rows or not required, 'missing ' + key)
    return rows


def name(row):
    label = row.get('name', '')
    check(type(label) is str and len(label) <= 1024, 'invalid or oversized name')
    return label


def unique(pairs):
    obj = dict(pairs)
    check(len(obj) == len(pairs), 'duplicate JSON property')
    return obj


def real(text):
    value = float(text)
    check(math.isfinite(value), 'nonfinite JSON number')
    return value


def read(path):
    check(not path.is_symlink() and path.is_file(), 'expected a regular GLB file')
    size = path.stat().st_size
    with path.open('rb') as f:
        magic, version, total = struct.unpack('<4sII', f.read(12))
        check(magic == b'glTF' and version == 2 and total == size, 'bad GLB header or size')
        binary = None
        doc = None
        extra = 0
        while f.tell() < total:
            length, kind = struct.unpack('<I4s', f.read(8))
            check(length % 4 == 0 and f.tell() + length <= total, 'invalid chunk size')
            if doc is None:
                check(kind == b'JSON' and 0 < length <= 8 * 1024**2, 'require first JSON chunk up to 8 MiB')
                doc = json.loads(f.read(length).decode('utf-8'), object_pairs_hook=unique,
                                 parse_float=real, parse_constant=real)
                check(isinstance(doc, dict) and doc['asset']['version'] == '2.0', 'expected glTF 2.0')
            else:
                check(kind != b'JSON', 'duplicate JSON chunk')
                if kind == b'BIN\x00':
                    check(binary is None and extra == 0, 'duplicate or misplaced BIN chunk')
                    binary = length
                else:
                    extra += 1
                    check(extra <= 64, 'too many unknown chunks')
                f.seek(length, 1)
    check(doc is not None, 'empty GLB')
    return doc, binary, extra


def bounds(a, width):
    if 'min' not in a or 'max' not in a:
        return None
    lo, hi = a['min'], a['max']
    check(all(isinstance(v, list) and len(v) == width and
              all(type(n) in (int, float) and math.isfinite(n) for n in v) for v in (lo, hi)),
          'invalid accessor bounds')
    check(all(x <= y for x, y in zip(lo, hi)), 'inverted accessor bounds')
    return [lo, hi]


def inspect(args):
    doc, binary, extra = read(args.path)
    warnings, blockers = set(), set()
    if extra or doc.get('extensionsUsed') or doc.get('extensionsRequired'):
        warnings.add('Extensions and unknown chunks are not decoded.')
    buffers = objects(doc, 'buffers')
    views = objects(doc, 'bufferViews')
    access = objects(doc, 'accessors')
    images = objects(doc, 'images')
    meshes = objects(doc, 'meshes')
    materials = objects(doc, 'materials')
    nodes = objects(doc, 'nodes')
    skins = objects(doc, 'skins')
    animations = objects(doc, 'animations')
    refs = []
    for kind, rows in [('buffers', buffers), ('images', images)]:
        for i, row in enumerate(rows):
            if kind == 'buffers':
                number(row['byteLength'], 1)
            if kind == 'images' and 'uri' in row and 'bufferView' in row:
                raise ValueError('image has conflicting source fields')
            if 'uri' in row:
                uri = row['uri']
                check(isinstance(uri, str) and uri.strip(), 'invalid URI')
                if not uri.lower().startswith('data:'):
                    refs.append(f'{kind}[{i}]')
                else:
                    warnings.add('Embedded data URIs were not decoded.')
            elif kind == 'buffers':
                check(i == 0 and binary is not None and 0 <= binary - row['byteLength'] <= 3,
                      'buffer length does not match BIN chunk')
            else:
                item(views, row['bufferView'])
    if binary is not None:
        check(buffers and 'uri' not in buffers[0], 'unreferenced BIN chunk')
    if refs:
        blockers.add('External resources require review or embedding.')
    for view in views:
        buf = item(buffers, view['buffer'])
        check(number(view.get('byteOffset', 0)) + number(view['byteLength'], 1) <= buf['byteLength'],
              'bufferView exceeds buffer')
    for a in access:
        component = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}[number(a['componentType'])]
        width = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT2': 4, 'MAT3': 9, 'MAT4': 16}[a['type']]
        count = number(a['count'], 1)
        if 'sparse' in a or 'bufferView' not in a:
            warnings.add('Sparse, implicit or extension-backed accessor data needs separate review.')
        if 'bufferView' in a:
            view = item(views, a['bufferView'])
            step = number(view.get('byteStride', width * component), 1)
            end = number(a.get('byteOffset', 0)) + (count - 1) * step + width * component
            check(step >= width * component and end <= view['byteLength'], 'accessor exceeds bufferView')
    for node in nodes:
        for key, rows in [('mesh', meshes), ('skin', skins)]:
            if key in node:
                item(rows, node[key])
        for child in node.get('children', []):
            item(nodes, child)
    rig = []
    for skin in skins:
        joints = skin['joints']
        check(isinstance(joints, list) and joints, 'invalid joints')
        for joint in joints:
            item(nodes, joint)
        rig.append({'name': name(skin), 'joint_count': len(joints)})
    tris = vertices = 0
    geometry = []
    for mesh in meshes:
        primitives = objects(mesh, 'primitives', True)
        mt = mv = 0
        boxes = []
        for p in primitives:
            pos = item(access, p['attributes']['POSITION'])
            check(pos['type'] == 'VEC3', 'position must be VEC3')
            boxes.append(bounds(pos, 3))
            mv += pos['count']
            if 'material' in p:
                item(materials, p['material'])
            n = pos['count']
            if 'indices' in p:
                idx = item(access, p['indices'])
                check(idx['type'] == 'SCALAR' and idx['componentType'] in (5121, 5123, 5125),
                      'invalid indices')
                n = idx['count']
            mode = number(p.get('mode', 4))
            check(mode <= 6, 'bad primitive mode')
            if mode == 4:
                check(n % 3 == 0, 'triangle count mismatch')
                mt += n // 3
            elif mode >= 5:
                check(n >= 3, 'short triangle strip or fan')
                mt += n - 2
            else:
                warnings.add('Point and line modes contribute zero triangles.')
        extents = None
        if all(boxes):
            extents = [[op(column) for column in zip(*(b[i] for b in boxes))]
                       for i, op in enumerate((min, max))]
        else:
            warnings.add('Some local POSITION bounds are unavailable.')
        geometry.append({'name': name(mesh), 'vertices': mv, 'triangles': mt, 'local_min_max': extents})
        tris += mt
        vertices += mv
    if not meshes:
        warnings.add('No mesh definitions. Check whether an animation-only asset was intended.')
    clips = []
    for clip in animations:
        samplers = objects(clip, 'samplers', True)
        channels = []
        starts, ends = [], []
        times = []
        for sampler in samplers:
            clock = item(access, sampler['input'])
            item(access, sampler['output'])
            check(clock['type'] == 'SCALAR' and clock['componentType'] == 5126, 'invalid animation clock')
            times.append(bounds(clock, 1))
        for channel in objects(clip, 'channels', True):
            span = item(times, channel['sampler'])
            if span:
                starts.append(span[0][0])
                ends.append(span[1][0])
            target = channel['target']
            prop = target['path']
            check(prop in ('rotation', 'translation', 'scale', 'weights', 'pointer'), 'invalid channel path')
            node = target.get('node')
            if node is not None:
                item(nodes, node)
            elif prop != 'pointer':
                warnings.add('An animation channel has no target node.')
            channels.append({'node': node, 'path': prop})
        duration = max(ends) - min(starts) if len(starts) == len(channels) else None
        if duration is None:
            warnings.add('Some animation time ranges are unavailable.')
        else:
            check(min(starts) >= 0 and math.isfinite(duration), 'invalid animation time range')
            if duration == 0:
                warnings.add('An animation has zero declared time span.')
        clips.append({'name': name(clip), 'duration_s': duration, 'channels': channels})
    for key, actual in [('triangles', tris), ('vertices', vertices), ('materials', len(materials))]:
        limit = getattr(args, 'max_' + key)
        if limit is not None and actual > limit:
            blockers.add(f'{key} exceeds {limit}')
    labels = [c['name'] for c in clips]
    if len(set(labels)) != len(labels) or any(not n.strip() for n in labels):
        warnings.add('Unnamed or repeated clips need stable identifiers before integration.')
    for label in set(args.require_clip):
        if not label.strip() or labels.count(label) != 1:
            blockers.add(f'Missing or ambiguous clip: {label}')
    return {'scope': 'Selected GLB metadata checks. Per-primitive estimates exclude instances and transforms.',
            'vertices': vertices, 'triangles': tris, 'meshes': geometry,
            'materials': [name(m) for m in materials], 'nodes': [name(n) for n in nodes],
            'skins': rig, 'clips': clips, 'external_references': refs,
            'warnings': sorted(warnings), 'blockers': sorted(blockers)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path', type=Path)
    parser.add_argument('--require-clip', action='append', default=[])
    for key in ('triangles', 'vertices', 'materials'):
        parser.add_argument('--max-' + key, type=lambda x: number(int(x)))
    try:
        result = inspect(parser.parse_args())
        print(json.dumps(result, allow_nan=False, indent=2))
        return int(bool(result['blockers']))
    except (OSError, ValueError, KeyError, TypeError, struct.error, AttributeError, OverflowError,
            RecursionError) as exc:
        print(json.dumps({'error': 'GLB metadata could not be checked', 'detail': str(exc)[:240]}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
