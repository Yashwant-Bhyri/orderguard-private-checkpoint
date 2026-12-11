from types import SimpleNamespace as NS
import unittest

from research.offline_operator_wire.lineage import observed_prefix


class LineageTests(unittest.TestCase):
    def test_exact_anchor_in_verified_writer_prefix(self):
        def verifier(cut):
            self.assertEqual(cut, ("synthetic", 4, 42, "C4"))
            return [{"head": v} for v in ("C1", "C2", "C3", "C4")]
        stock = NS(_last=lambda _: (4, "C4"), _prefix=verifier)
        routes = NS(Cut=lambda *fields: fields)
        self.assertEqual(observed_prefix(stock, routes, "synthetic", 42,
                         NS(committed_seq=3, head_sha256="C3")), (4, "C4"))
        with self.assertRaisesRegex(ValueError, "not in the verified prefix"):
            observed_prefix(stock, routes, "synthetic", 42,
                            NS(committed_seq=3, head_sha256="different-C3"))

    def test_never_accepts_a_head_if_prefix_verification_fails(self):
        def bad(_):
            raise ValueError("broken chain")
        with self.assertRaisesRegex(ValueError, "broken chain"):
            observed_prefix(NS(_last=lambda _: (4, "C4"), _prefix=bad),
                            NS(Cut=lambda *fields: fields), "synthetic", 42,
                            NS(committed_seq=3, head_sha256="C3"))
