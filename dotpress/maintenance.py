from threading import Event, Lock


class Pause:
    def __init__(self, event='pack.half'):
        self.event = event
        self.reached = Event()
        self.released = Event()
        self._lock = Lock()
        self.count = None

    def __call__(self, event, count):
        if event != self.event:
            return
        with self._lock:
            if self.count is not None:
                return
            self.count = count
            self.reached.set()
        if not self.released.wait(30):
            raise TimeoutError('停顿未解除')

    def wait(self):
        if not self.reached.wait(15):
            raise TimeoutError('未到达写入观察点')
        return self.count

    def resume(self):
        self.released.set()
