import json
from pathlib import Path
import tempfile
import unittest

import build


class TranslationTests(unittest.TestCase):
    def test_legacy_encoding(self):
        groups = {'A': [('1', 0xdeadbeef, '石')]}
        expected = bytes.fromhex('01000000 feffffff 41000000 01000000 '
                                 'feffffff 31000000 efbeadde feffffff f3770000')
        self.assertEqual(build.encode(groups), expected)

    def test_mod_merge(self):
        with tempfile.TemporaryDirectory() as folder:
            mods = Path(folder)
            mod = mods / '1234567890.jsonl'
            rows = [dict(namespace='Content', en='Ember Seed Crate', zh='余烬种子箱'),
                    dict(namespace='ExampleMod', key='OpenCrate', en='Open crate', zh='打开箱子')]
            mod.write_text('\n'.join(map(json.dumps, rows)), encoding='utf8')
            groups, base, added = build.collect(build.ROOT / 'Base', mods)
            self.assertEqual((base, added), (18514, 2))
            number = build.source_hash('Ember Seed Crate')
            self.assertEqual(groups['Content'][-1], (str(number), number, '余烬种子箱'))
            self.assertEqual(groups['ExampleMod'][0][0], 'OpenCrate')
            self.assertIn('打开箱子'.encode('utf-16-le'), build.encode(groups))
            mod.write_text(json.dumps(dict(namespace='Content', en='Stone', zh='石')), encoding='utf8')
            with self.assertRaisesRegex(ValueError, '3981075499.*重复'):
                build.collect(build.ROOT / 'Base', mods)

    def test_invalid_rows(self):
        for row in [dict(namespace='Content', en='Name: {0}', zh='名称'),
                    dict(namespace='GraphLiteral', en='%s %i', zh='%i %s'),
                    dict(namespace='Test', en='Name', zh='名称'),
                    dict(namespace='Content', en='Stone', zh='')]:
            with self.subTest(row=row), self.assertRaises(ValueError):
                build.parse_row(row, None)
        with self.assertRaises(ValueError):
            json.loads('{"zh":"a","zh":"b"}', object_pairs_hook=build.unique_fields)
