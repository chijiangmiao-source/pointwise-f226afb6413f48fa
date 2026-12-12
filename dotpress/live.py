from .head import Uncalibrated, read
from .orders import Order
from .rack import hang, take
from .values import difference, move
from .window import Window


class Desk:
    def __init__(self, image):
        self.rack = dict(image.tickets)
        self.window = Window(image.codes, self.rack)

    def accept(self, request, append):
        codes = self.window.visible
        next_rack = self.rack.copy()
        if request.kind == 'install':
            if codes is not None:
                raise ValueError('已经初装')
        elif codes is None:
            raise Uncalibrated()
        elif request.kind == 'trial':
            hang(next_rack, request.ticket, request.data)
        elif request.kind == 'heat':
            actual = difference(codes, move(codes, request.data))
            request = Order('heat', data=actual)
        else:
            take(next_rack, request.ticket)
        append(request)
        self.window.push(request, next_rack)
        self.rack = next_rack

    def snapshot(self):
        return read(self.window.visible, self.rack)
