"""Offline checks independent of downloaded weights."""
import json
from pathlib import Path
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from bigdata.ai_service.semeval_v2_adapter import BartphoSemEvalAdapter
from scripts.benchmarks import install_ha1 as ha


class HA1(unittest.TestCase):
    def test_inventory(self):
        files = list(ha.inventory())
        self.assertEqual(len({path for _, path in files}), 14)
        self.assertEqual({path.name for _, path in files if path.suffix in {'.pt','.safetensors'}},
                         {'phobert_aste_weights.pt','model.safetensors'})

    def test_activation_requires_verified_pair(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / 'active.json'
            with patch.object(ha, 'ACTIVE', marker), patch.object(ha, 'ROOT', Path(tmp)):
                self.assertEqual(ha.active_pair(), {})
                marker.write_text(json.dumps(dict(revision='other')))
                self.assertEqual(ha.active_pair(), {})
                marker.write_text(json.dumps(dict(revision=ha.REV)))
                with self.assertRaises(ValueError):
                    ha.active_pair()

    def test_surface_spans(self):
        model = object.__new__(BartphoSemEvalAdapter)
        model.num_beams, model.surface, model.delimiter = 4, True, '|'
        for raw, count in [('( Thủ Đức | ngập | NEG )', 1), ('( Hà Nội | ngập | NEG )', 0),
                           ('( Thủ Đức | ngập | BAD )', 0), ('[]', 0)]:
            model.predictor = SimpleNamespace(predict=lambda *args, **kwargs: {
                'raw_output': raw, 'triplets':[{'polarity':'NEG'}]})
            result = model.predict('Thủ Đức ngập.')
            self.assertEqual(len(result['triplets']), count)
            if count:
                self.assertEqual(result['triplets'][0],
                                 dict(aspect='Thủ Đức', opinion='ngập', polarity='NEG'))
