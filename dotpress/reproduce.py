from tempfile import TemporaryDirectory
from . import Reading
from .demo import accident
from .samples import stripe


def check():
    with TemporaryDirectory() as root:
        old, live, cold = accident(root)
    before = Reading(bytes(stripe(240)), ('P',), 0, '放行')
    expected = Reading(bytes(stripe(245)), (), 0, '放行')
    wrong = Reading(bytes(stripe(255)), (), 3, '停印')
    if (old, live, cold) == (before, expected, wrong):
        print('LATE_TRIAL_STOP')
        return 1
    if (old, live, cold) != (before, expected, expected):
        raise AssertionError('压实期间的读点或接班结果异常')
    return 0


if __name__ == '__main__':
    raise SystemExit(check())
