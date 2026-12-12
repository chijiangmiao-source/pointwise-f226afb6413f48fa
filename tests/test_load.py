from hashlib import shake_256, sha256
from tempfile import TemporaryDirectory
import unittest
from dotpress import Press, usage


def row(seed, three):
    data = bytearray(shake_256(seed.encode('ascii')).digest(4096))
    data[17:20] = bytes([three & 255]) * 3
    return data


def ticket(i):
    return memoryview(row(f'T{i}', {0: 40, 1: 10}.get(i, 0))).cast('b')


def heat(i):
    data = row(f'H{i}', -10 if i == 0 else 0)
    if i >= 8:
        data[:512] = bytes(512)
    return memoryview(data).cast('b')


RULINGS = (7, 1, 9, 4, 2, 10, 6, 3, 8, 5, 11, 0)


class LoadTests(unittest.TestCase):
    def test_twelve_drying(self):
        with TemporaryDirectory() as root:
            sizes = []
            def observe(event, count):
                sizes.append(usage(root))
            with Press(root, observe) as p:
                p.install(row('start', 240))
                for i in range(12):
                    p.trial(f'T{i}', ticket(i))
                for i in range(512):
                    p.heat(heat(i))
                p.compact()
            with Press(root, observe) as p:
                self.assertEqual(len(p.snapshot().pending), 12)
                for i in RULINGS:
                    p.rule(f'T{i}', i % 3 != 2)
                p.compact()
                live = p.snapshot()
            with Press(root, observe) as p:
                view = p.snapshot()
                peak = max(sizes + [usage(root)])
                digest = sha256(view.codes).hexdigest()
                print('保持内存峰值', peak, '字节', '全表摘要', digest, '最长', view.longest, view.decision)
                self.assertLessEqual(peak, 1048576)
                self.assertEqual(view, live)
                self.assertEqual(view.pending, ())
                self.assertEqual(digest, '54341d5dd90ba5a12a1a6e671d48f50aaccbfda60535a36a95900c9106441b7d')
                self.assertEqual((view.longest, view.decision), (5, '停印'))
