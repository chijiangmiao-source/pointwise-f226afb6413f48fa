from dataclasses import dataclass
from .banks import Base, latest, publish
from .rollup import Rollup


@dataclass(frozen=True)
class Recovered:
    base: Base
    tip: int
    current: object


def recover(chip, ring):
    base = latest(chip)
    tip = base.cut
    state = Rollup(base.value)
    for item in ring.after(tip):
        state.consume(item)
        tip += 1
    return Recovered(base, tip, state.result())


def consolidate(chip, ring, base, cut):
    state = Rollup(base.value)
    for item in ring.after(base.cut, cut):
        state.consume(item)
    fresh = Base(base.generation + 1, cut, state.result())
    publish(chip, fresh)
    return fresh
