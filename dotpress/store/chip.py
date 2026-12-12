import os
from .retention import provision
from .layout import PAGE, offset


class Chip:
    def __init__(self, root, hook=None):
        self.fd = provision(root)
        self.hook = hook

    def notify(self, event, count):
        if self.hook is not None:
            self.hook(event, count)

    def read(self, page):
        data = os.pread(self.fd, PAGE, offset(page))
        if len(data) != PAGE:
            raise OSError('短读')
        return data

    def put(self, page, data, signal=None):
        if len(data) != PAGE:
            raise ValueError('页长无效')
        pos = offset(page)
        half = PAGE // 2
        for i in (0, half):
            n = os.pwrite(self.fd, data[i:i + half], pos + i)
            if n != half:
                raise OSError('短写')
            if not i and signal:
                os.fsync(self.fd)
                self.notify(signal, n)
        os.fsync(self.fd)

    def close(self):
        if self.fd is not None:
            os.close(self.fd)
            self.fd = None
