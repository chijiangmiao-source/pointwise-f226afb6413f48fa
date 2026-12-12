from tempfile import TemporaryDirectory
import unittest
from dotpress import Press, Uncalibrated
from dotpress.power import interrupt
from dotpress.samples import stripe


class PowerTests(unittest.TestCase):
    def test_cuts(self):
        for point in ('wal.half', 'wal.committed'):
            for op in ('install', 'trial', 'heat', 'rule'):
                with self.subTest(point=point, op=op), TemporaryDirectory() as root:
                    committed = point == 'wal.committed'
                    with Press(root) as p:
                        if op != 'install':
                            p.install(stripe(240))
                        if op == 'rule':
                            p.trial('P', stripe(40))
                        p.compact()
                    interrupt(root, op, point)
                    with Press(root) as p:
                        if op == 'install' and not committed:
                            with self.assertRaises(Uncalibrated):
                                p.snapshot()
                            p.install(stripe(240))
                        pending = (op == 'trial' and committed) or (op == 'rule' and not committed)
                        self.assertEqual(p.snapshot().pending, ('P',) if pending else ())
                        code = {'heat': 250, 'rule': 255}.get(op, 240) if committed else 240
                        self.assertEqual(p.snapshot().codes, bytes(stripe(code)))
                        if pending:
                            p.rule('P', False)
                        p.heat(stripe(-1))
                        p.compact()
                    with Press(root) as p:
                        self.assertEqual(p.snapshot().codes, bytes(stripe(code - 1)))
                        self.assertEqual(p.snapshot().pending, ())
