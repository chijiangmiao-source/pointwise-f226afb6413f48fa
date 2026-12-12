from .layout import CAPACITY
from .ring import Ring
from .recovery import recover, consolidate


class Journal:
    def __init__(self, chip):
        self.chip = chip
        self.ring = Ring(chip)
        restored = recover(chip, self.ring)
        self.base = restored.base
        self.tip = restored.tip
        self.initial = restored.current

    def room(self):
        return CAPACITY - (self.tip - self.base.cut)

    def append(self, item):
        if self.room() <= 0:
            raise BufferError('日志区已满')
        self.ring.write(self.tip + 1, item)
        self.tip += 1

    def freeze(self):
        return self.base, self.tip

    def build(self, frozen):
        return consolidate(self.chip, self.ring, *frozen)

    def complete(self, fresh):
        if not self.base.cut <= fresh.cut <= self.tip:
            raise OSError('压实进度无效')
        self.base = fresh
