from ..rack import hang, take
from ..values import move
from .image import Image


class Rollup:
    def __init__(self, base):
        self.codes = base.codes
        self.waiting = dict(base.tickets)

    def consume(self, item):
        if item.kind == 'install':
            self.codes = item.data
        elif item.kind == 'trial':
            hang(self.waiting, item.ticket, item.data)
        elif item.kind == 'heat':
            self.codes = move(self.codes, item.data)
        else:
            adjustment = take(self.waiting, item.ticket)
            if item.kind == 'pass':
                self.codes = move(self.codes, adjustment)

    def result(self):
        return Image(self.codes, tuple(self.waiting.items()))
