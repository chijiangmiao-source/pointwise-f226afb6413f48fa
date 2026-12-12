from concurrent.futures import ThreadPoolExecutor
from tempfile import TemporaryDirectory
import unittest
from dotpress import Press, Reading
from dotpress.demo import accident
from dotpress.maintenance import Pause
from dotpress.power import interrupt
from dotpress.samples import drying, stripe


class TrialTests(unittest.TestCase):
    def test_online(self):
        for heat, code in ((10, 245), (20, 255)):
            with self.subTest(heat=heat), TemporaryDirectory() as root, Press(root) as p:
                p.install(stripe(255))
                p.trial('P', stripe(-20))
                p.heat(stripe(heat))
                self.assertEqual(p.snapshot().codes, bytes(stripe(255)))
                p.rule('P', True)
                self.assertEqual(p.snapshot().codes, bytes(stripe(code)))

    def test_order_across_restart(self):
        for reverse, code in ((False, 245), (True, 255)):
            with self.subTest(reverse=reverse), TemporaryDirectory() as root:
                with Press(root) as p:
                    drying(p, reverse)
                    p.compact()
                with Press(root) as p:
                    self.assertEqual(p.snapshot(), Reading(bytes(stripe(240)), ('P',), 0, '放行'))
                    p.rule('P', True)
                    self.assertEqual(p.snapshot().codes, bytes(stripe(code)))

    def test_interrupted_pack(self):
        with TemporaryDirectory() as root:
            old, live, cold = accident(root)
            self.assertEqual(old, Reading(bytes(stripe(240)), ('P',), 0, '放行'))
            self.assertEqual(live, Reading(bytes(stripe(245)), (), 0, '放行'))
            self.assertEqual(cold, live)

    def test_finished_pack(self):
        with TemporaryDirectory() as root:
            pause = Pause()
            with Press(root, pause) as p, ThreadPoolExecutor(1) as pool:
                drying(p)
                job = pool.submit(p.compact)
                try:
                    pause.wait()
                    p.rule('P', True)
                    self.assertEqual(p.snapshot().codes, bytes(stripe(245)))
                finally:
                    pause.resume()
                job.result()
            with Press(root) as p:
                self.assertEqual(p.snapshot(), Reading(bytes(stripe(245)), (), 0, '放行'))

    def test_rule_cut_with_history(self):
        for point in ('wal.half', 'wal.committed'):
            with self.subTest(point=point), TemporaryDirectory() as root:
                with Press(root) as p:
                    drying(p)
                    p.compact()
                interrupt(root, 'rule', point)
                with Press(root) as p:
                    if point == 'wal.half':
                        self.assertEqual(p.snapshot(), Reading(bytes(stripe(240)), ('P',), 0, '放行'))
                        p.rule('P', True)
                    self.assertEqual(p.snapshot(), Reading(bytes(stripe(245)), (), 0, '放行'))
                    p.heat(stripe(5))
                    p.compact()
                with Press(root) as p:
                    self.assertEqual(p.snapshot(), Reading(bytes(stripe(250)), (), 3, '停印'))
