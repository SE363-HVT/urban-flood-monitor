import unittest

from scripts.eval.audit_bartpho_alignment import verify_row


class AlignmentTest(unittest.TestCase):
    def test_exact_and_noncontiguous(self):
        row = dict(line_idx=0, tokens='Đường A ngập rất sâu'.split(),
                   raw_output='(Đường A|ngập rất sâu|NEG); (Đường A|ngập sâu|NEG)',
                   unaligned_count=1)
        txt = "Đường A ngập rất sâu####[([0, 1], [2, 3, 4], 'NEG')]"
        self.assertEqual(verify_row(row, 0, txt), 1)
        with self.assertRaises(ValueError):
            verify_row(row, 1, txt)
        with self.assertRaises(ValueError):
            verify_row(dict(row, unaligned_count=0), 0, txt)

    def test_empty(self):
        row = dict(line_idx=0, tokens=['A'], raw_output='[]', unaligned_count=0)
        self.assertEqual(verify_row(row, 0, 'A####[]'), 0)
