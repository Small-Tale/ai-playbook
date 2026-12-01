"""Read two saved Sketch archives and report candidate design changes as JSON."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
from zipfile import BadZipFile, ZipFile

DESIGN_FIELDS = (
    'name', 'frame', 'isVisible', 'rotation', 'isFlippedHorizontal', 'isFlippedVertical',
    'style', 'sharedStyleID', 'attributedString', 'overrideValues', 'symbolID',
    'flow', 'isFlowHome', 'points', 'shapeType', 'image', 'fills', 'contextSettings',
    'horizontalSizing', 'verticalSizing', 'horizontalPins', 'verticalPins',
    'resizingConstraint', 'resizingType',
    'layout', 'groupLayout', 'stackLayout', 'clipsContents', 'hasClippingMask', 'clippingMaskMode',
)


def read_layers(path):
    layers = {}

    def visit(node, parent=None):
        layer_id = node['do_objectID']
        if layer_id in layers:
            raise ValueError(f'duplicate Sketch layer ID: {layer_id}')
        name = node.get('name', '')
        parent_path = layers[parent]['path'] if parent else []
        parent_position = layers[parent]['canvas_origin'] if parent else [0, 0]
        frame = node.get('frame')
        transformed = node.get('rotation') or node.get('isFlippedHorizontal') or node.get('isFlippedVertical')
        if transformed or parent_position is None:
            origin = None
        elif frame:
            origin = [parent_position[0] + frame['x'], parent_position[1] + frame['y']]
        else:
            origin = parent_position

        layers[layer_id] = {
            'type': node['_class'],
            'path': [*parent_path, name],
            'parent': parent,
            'canvas_origin': origin,
            'fields': {key: node[key] for key in DESIGN_FIELDS if key in node},
        }
        for child in node.get('layers', ()):
            visit(child, layer_id)

    try:
        with ZipFile(path) as archive:
            document = json.loads(archive.read('document.json'))
            for page in document['pages']:
                visit(json.loads(archive.read(page['_ref'] + '.json')))
    except (BadZipFile, KeyError, TypeError, json.JSONDecodeError) as error:
        raise ValueError(f'cannot read Sketch archive {path}: {error}') from error
    return layers


def layer_ref(layer_id, layer):
    return {'id': layer_id, 'type': layer['type'], 'path': layer['path']}


def subtree_roots(layers, unmatched):
    return [
        layer_ref(layer_id, layer)
        for layer_id, layer in layers.items()
        if layer_id in unmatched and layer['parent'] not in unmatched
    ]


def sibling_orders(layers, common):
    by_parent = defaultdict(list)
    for layer_id, layer in layers.items():
        if layer_id in common:
            by_parent[layer['parent']].append(layer_id)
    return by_parent


def compare(before, after):
    shared = before.keys() & after.keys()
    changed = []
    same_parent = set()
    for layer_id, new in after.items():
        if layer_id not in shared:
            continue
        old = before[layer_id]
        differences = {
            key: {'before': old['fields'].get(key), 'after': new['fields'].get(key)}
            for key in DESIGN_FIELDS if old['fields'].get(key) != new['fields'].get(key)
        }
        if old['parent'] == new['parent']:
            same_parent.add(layer_id)
        else:
            differences['parent'] = {'before': old['parent'], 'after': new['parent']}
        if old['type'] != new['type']:
            differences['type'] = {'before': old['type'], 'after': new['type']}
        if differences:
            changed.append({
                **layer_ref(layer_id, new),
                'before_path': old['path'],
                'canvas_origin': {'before': old['canvas_origin'], 'after': new['canvas_origin']},
                'changes': differences,
            })

    def flow_layers(layers):
        return {
            layer_id: {
                **layer_ref(layer_id, layer),
                'canvas_origin': layer['canvas_origin'],
                'frame': layer['fields'].get('frame'),
                'flow': layer['fields']['flow'],
            }
            for layer_id, layer in layers.items() if layer['fields'].get('flow')
        }

    before_flows = flow_layers(before)
    after_flows = flow_layers(after)
    before_order = sibling_orders(before, same_parent)
    after_order = sibling_orders(after, same_parent)
    return {
        'matched_layers': len(shared),
        'added_subtree_roots': subtree_roots(after, after.keys() - shared),
        'removed_subtree_roots': subtree_roots(before, before.keys() - shared),
        'changed_layers': changed,
        'prototype_links': [
            {'before': before_flows.get(layer_id), 'after': after_flows.get(layer_id)}
            for layer_id in dict.fromkeys([*after_flows, *before_flows])
        ],
        'reordered_siblings': [
            {'parent_id': parent, 'before': before_order[parent], 'after': order}
            for parent, order in after_order.items() if before_order[parent] != order
        ],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('baseline', type=Path)
    parser.add_argument('edited', type=Path)
    args = parser.parse_args()
    try:
        result = compare(read_layers(args.baseline), read_layers(args.edited))
    except (OSError, ValueError) as error:
        parser.exit(1, f'{error}\n')
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
