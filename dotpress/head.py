from dataclasses import dataclass


class Uncalibrated(RuntimeError):
    def __init__(self):
        super().__init__('未校准')


@dataclass(frozen=True)
class Reading:
    codes: bytes
    pending: tuple
    longest: int
    decision: str


def read(codes, pending):
    if codes is None:
        raise Uncalibrated()
    best = run = 0
    for code in codes:
        run = run + 1 if code >= 250 else 0
        best = max(run, best)
    return Reading(codes, tuple(pending), best, '停印' if best >= 3 else '放行')
