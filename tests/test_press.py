from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
import unittest
from dotpress import Press, Reading, Uncalibrated, usage
from dotpress.maintenance import Pause
from dotpress.samples import stripe


class PressTests(unittest.TestCase):
    def test_empty_limits_and_reopen(self):
        with TemporaryDirectory() as root:
            with Press(root) as p:
                with self.assertRaises(Uncalibrated):
                    p.snapshot()
                with self.assertRaises(Uncalibrated):
                    p.heat(stripe(2))
                with self.assertRaises(ValueError):
                    p.install([0] * 4095)
                p.install([0, 128, 249, 250, 251, 255, 5, 250] + [0] * 4088)
                before = p.snapshot()
                self.assertEqual((before.longest, before.decision), (3, '停印'))
                p.heat([-128, 127, 127, -128, 0, 127, -128, 0] + [0] * 4088)
                for d in (128, -129):
                    with self.assertRaises(ValueError):
                        p.heat(stripe(d))
                p.compact()
            with Press(root) as p:
                with self.assertRaises(ValueError):
                    p.install(stripe(1))
                expected = bytes([0, 255, 255, 122, 251, 255, 0, 250]) + bytes(4088)
                self.assertEqual(p.snapshot(), Reading(expected, (), 2, '放行'))

    def test_slots(self):
        with TemporaryDirectory() as root:
            with Press(root) as p:
                p.install(stripe(30))
                for n in range(12):
                    p.trial(str(n), stripe(n))
                pending = p.snapshot()
                with self.assertRaises(ValueError):
                    p.trial('more', stripe(9))
                with self.assertRaises(ValueError):
                    p.rule('missing', True)
                self.assertEqual(p.snapshot(), pending)
                p.rule('7', False)
                p.trial('more', stripe(9))
                p.rule('more', True)
                with self.assertRaises(ValueError):
                    p.rule('more', False)
                p.compact()
            with Press(root) as p:
                self.assertEqual(p.snapshot().codes, bytes(stripe(39)))
                self.assertEqual(len(p.snapshot().pending), 11)

    def test_heat_while_packing(self):
        with TemporaryDirectory() as root:
            pause = Pause()
            with Press(root, pause) as p, ThreadPoolExecutor(2) as pool:
                p.install(stripe(240))
                for _ in range(22):
                    p.heat(stripe(0))
                old = p.snapshot()
                job = pool.submit(p.compact)
                try:
                    self.assertEqual(pause.wait(), 2048)
                    def update():
                        p.heat(stripe(10))
                        return p.snapshot()
                    view = pool.submit(update).result(timeout=10)
                    self.assertFalse(job.done())
                    self.assertEqual(view, Reading(bytes(stripe(250)), (), 3, '停印'))
                    self.assertEqual(old, Reading(bytes(stripe(240)), (), 0, '放行'))
                finally:
                    pause.resume()
                job.result()
            with Press(root) as p:
                self.assertEqual(p.snapshot(), view)
                for _ in range(30):
                    p.heat(stripe(-1))
                self.assertLessEqual(usage(root), 1048576)
            with Press(root) as p:
                self.assertEqual(p.snapshot().codes, bytes(stripe(220)))
