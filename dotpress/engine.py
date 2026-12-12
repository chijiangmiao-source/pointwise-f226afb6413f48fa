from threading import Condition
from .live import Desk
from .store.journal import Journal


class Engine:
    def __init__(self, chip):
        self.gate = Condition()
        self.log = Journal(chip)
        self.desk = Desk(self.log.initial)
        self.busy = False
        self.closed = False

    def check(self):
        if self.closed:
            raise RuntimeError('已关机')

    def _start(self):
        self.busy = True
        return self.log.freeze()

    def _build(self, frozen):
        try:
            fresh = self.log.build(frozen)
            with self.gate:
                self.log.complete(fresh)
        finally:
            with self.gate:
                self.busy = False
                self.gate.notify_all()

    def compact(self):
        with self.gate:
            self.gate.wait_for(lambda: not self.busy)
            self.check()
            frozen = self._start()
        self._build(frozen)

    def submit(self, request):
        while True:
            with self.gate:
                self.check()
                if self.log.room() > (0 if self.busy else 1):
                    self.desk.accept(request, self.log.append)
                    return
                if self.busy:
                    self.gate.wait()
                    continue
                frozen = self._start()
            self._build(frozen)

    def snapshot(self):
        with self.gate:
            self.check()
            return self.desk.snapshot()

    def close(self):
        with self.gate:
            self.gate.wait_for(lambda: not self.busy)
            self.closed = True
            self.log.chip.close()
