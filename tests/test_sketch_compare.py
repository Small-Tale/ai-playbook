from copy import deepcopy
import json
from pathlib import Path
import runpy
import tempfile
import unittest
from zipfile import ZipFile

HELPER = Path(__file__).resolve().parents[1] / 'skills/sketch-review-edits/scripts/compare.py'
SKETCH_COMPARE = runpy.run_path(str(HELPER))
compare = SKETCH_COMPARE['compare']
read_layers = SKETCH_COMPARE['read_layers']


def layer(layer_id, kind='group', x=0, children=None, **fields):
    return {
        'do_objectID': layer_id,
        '_class': kind,
        'name': layer_id,
        'frame': {'x': x, 'y': 0, 'width': 50, 'height': 20},
        'layers': children or [],
        **fields,
    }


def archive(path, page):
    with ZipFile(path, 'w') as file:
        file.writestr('document.json', json.dumps({'pages': [{'_ref': 'pages/page'}]}))
        file.writestr('pages/page.json', json.dumps(page))


class SketchCompareTests(unittest.TestCase):
    def test_in_place_edit_compares_saved_revisions_and_preserves_both(self):
        label = layer('Label', kind='text', attributedString={'string': 'Change project'})
        hotspot = layer(
            'Link', kind='MSImmutableHotspotLayer', x=10, flow={'destinationArtboardID': 'Target'},
        )
        original = layer('Page', kind='page', children=[layer('Group', x=20, children=[label, hotspot])])
        edited = deepcopy(original)
        group = edited['layers'][0]
        group['layerListExpandedType'] = 2
        group['layers'][0]['attributedString']['string'] = 'Change'
        group['layers'][0]['frame']['x'] = 80
        with tempfile.TemporaryDirectory() as folder:
            editable_path = Path(folder) / 'Editable.sketch'
            baseline_path = Path(folder) / 'Baseline.sketch'
            archive(editable_path, original)
            baseline_path.write_bytes(editable_path.read_bytes())
            archive(editable_path, edited)
            originals = [path.read_bytes() for path in (baseline_path, editable_path)]
            diff = compare(
                read_layers(baseline_path), read_layers(editable_path),
            )
            self.assertEqual([path.read_bytes() for path in (baseline_path, editable_path)], originals)

        self.assertEqual([item['id'] for item in diff['changed_layers']], ['Label'])
        self.assertEqual(diff['changed_layers'][0]['canvas_origin'], {'before': [20, 0], 'after': [100, 0]})
        self.assertEqual(diff['prototype_links'][0]['before'], diff['prototype_links'][0]['after'])
        self.assertEqual(diff['prototype_links'][0]['after']['canvas_origin'], [30, 0])

    def test_reports_subtree_roots_reparenting_and_sibling_order(self):
        label, existing_a, existing_b = (layer(key) for key in ('Label', 'Existing A', 'Existing B'))
        old = layer(
            'Page', children=[layer('Removed', children=[layer('Nested'), label]), existing_a, existing_b],
        )
        new = layer('Page', children=[existing_b, existing_a, layer('Added', children=[label])])
        with tempfile.TemporaryDirectory() as folder:
            before, after = (Path(folder) / name for name in ('Before.sketch', 'After.sketch'))
            archive(before, old)
            archive(after, new)
            diff = compare(read_layers(before), read_layers(after))
        self.assertEqual([item['id'] for item in diff['removed_subtree_roots']], ['Removed'])
        self.assertEqual([item['id'] for item in diff['added_subtree_roots']], ['Added'])
        self.assertEqual(
            diff['changed_layers'][0]['changes']['parent'], {'before': 'Removed', 'after': 'Added'},
        )
        self.assertEqual(diff['reordered_siblings'][0]['after'], ['Existing B', 'Existing A'])
