from . import records
from .layout import slot, PAGE, CAPACITY


class Ring:
    def __init__(self, chip):
        self.chip = chip

    def write(self, sequence, item):
        page = slot(sequence)
        body, mark = records.pack(sequence, item)
        self.chip.put(page, body, 'wal.half')
        self.chip.put(page + 1, mark)
        self.chip.notify('wal.committed', PAGE)

    def read(self, sequence):
        page = slot(sequence)
        return records.unpack(sequence, self.chip.read(page), self.chip.read(page + 1))

    def after(self, base, until=None):
        stop = base + CAPACITY if until is None else until
        if not base <= stop <= base + CAPACITY:
            raise OSError('日志范围无效')
        for seq in range(base + 1, stop + 1):
            event = self.read(seq)
            if event is None:
                if until is not None:
                    raise OSError('缺少已签收记录')
                break
            yield event
