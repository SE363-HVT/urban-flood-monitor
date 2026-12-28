"""Reproduce the published training sets without any private ballots."""
from pathlib import Path
import tempfile
import unittest
from scripts.dataset.phase_b_human import materialize, work, load, names, m0


class ReleaseTest(unittest.TestCase):
    def test_release(self):
        public = work / 'release_v1'
        methods = load(public / 'manifest.json')['methods']
        for metric, expected in [('reviewed', 500), ('human_accepted', 493),
                                 ('auto_pass_in_sample', 474), ('both_pass', 468),
                                 ('initial_pool', 2436), ('retained', 2396)]:
            self.assertEqual(sum(v[metric] for v in methods.values()), expected)
        with tempfile.TemporaryDirectory() as td:
            out = Path(td) / 'release'
            materialize(public, out)
            for name in names:
                folder = out / ('aste_v2_aug_' + name)
                for file in ('dev_triplets.txt', 'test_triplets.txt'):
                    self.assertEqual((folder / file).read_bytes(), (m0 / file).read_bytes())
                meta = load(folder / 'split_metadata.json')
                self.assertEqual(meta['audit']['errors'], 0)
                self.assertLess(meta['ks'], .25)
                self.assertEqual(meta['audit']['records'], 5504 + methods[name]['retained'])
                ids = load(folder / 'split_ids.json')['splits']
                self.assertEqual(len(set(ids['train'])), meta['audit']['records'])
                self.assertFalse(set(ids['train']).intersection(ids['test'] + ids['dev']))
