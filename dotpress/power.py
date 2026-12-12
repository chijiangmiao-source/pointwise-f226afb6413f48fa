import json
import os
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from . import Press, Reading
from .maintenance import Pause
from .samples import drying, stripe


def _cut(event, count, *views):
    rows = [[r.codes.hex(), r.pending, r.longest, r.decision] for r in views]
    print(json.dumps([event, count, rows]), flush=True)
    os._exit(73)


def _child(root, action, point):
    if action == 'overlap':
        pause = Pause(point)
        with Press(root, pause) as p, ThreadPoolExecutor(1) as worker:
            drying(p)
            old = p.snapshot()
            work = worker.submit(p.compact)
            try:
                count = pause.wait()
                p.rule('P', True)
                fresh = p.snapshot()
                if work.done():
                    work.result()
                    raise RuntimeError('未保持停顿')
                _cut(point, count, old, fresh)
            finally:
                pause.resume()
    else:
        def hook(event, count):
            if event == point:
                _cut(event, count)
        with Press(root, hook) as p:
            if action == 'heat':
                p.heat(stripe(10))
            elif action == 'trial':
                p.trial('P', stripe(40))
            elif action == 'rule':
                p.rule('P', True)
            elif action == 'install':
                p.install(stripe(240))
            else:
                raise ValueError(action)
    raise RuntimeError('没有命中停机点')


def interrupt(root, action, point):
    args = [sys.executable, '-B', '-m', 'dotpress.power', str(root), action, point]
    child = subprocess.run(args, capture_output=True, timeout=45)
    if child.returncode != 73:
        raise RuntimeError((child.returncode, child.stderr.decode(errors='replace')))
    event, count, rows = json.loads(child.stdout)
    if event != point or count != (2048 if point.endswith('.half') else 4096):
        raise RuntimeError('没有取得指定写入边界')
    return count, [Reading(bytes.fromhex(c), tuple(t), n, d) for c, t, n, d in rows]


if __name__ == '__main__':
    _child(*sys.argv[1:])
