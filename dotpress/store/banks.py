from dataclasses import dataclass
from . import blocks, image, seal
from .layout import bank_start, BODY_MAX, PAGE


@dataclass(frozen=True)
class Base:
    generation: int
    cut: int
    value: image.Image


def latest(chip):
    options = [Base(0, 0, image.Image())]
    for side in (0, 1):
        mark = seal.decode(b'DPB1', chip.read(bank_start(side)))
        if not mark or not 0 < mark.size <= BODY_MAX:
            continue
        data = blocks.read(chip, side, mark.size)
        if mark.matches(data):
            options.append(Base(mark.serial, mark.cut, image.load(data)))
    return max(options, key=lambda base: base.generation)


def publish(chip, base):
    side = base.generation % 2
    data = image.dump(base.value)
    blocks.write(chip, side, data)
    mark = seal.encode(b'DPB1', base.generation, base.cut, data)
    chip.put(bank_start(side), mark)
    chip.notify('pack.committed', PAGE)
