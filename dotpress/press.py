from . import orders
from .engine import Engine
from .store.chip import Chip


class Press:
    def __init__(self, root, hook=None):
        chip = Chip(root, hook)
        try:
            self.engine = Engine(chip)
        except BaseException:
            chip.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def close(self):
        self.engine.close()

    def install(self, codes):
        self.engine.submit(orders.install(codes))

    def heat(self, delta):
        self.engine.submit(orders.heat(delta))

    def trial(self, name, delta):
        self.engine.submit(orders.trial(name, delta))

    def rule(self, name, passed):
        self.engine.submit(orders.rule(name, passed))

    def snapshot(self):
        return self.engine.snapshot()

    def compact(self):
        self.engine.compact()
