from .layout import PAGE, BODY_MAX, bank_start


def _pages(side, size):
    if not 1 <= size <= BODY_MAX:
        raise ValueError('压实区容量不足')
    start = bank_start(side) + 1
    for pos in range(0, size, PAGE):
        yield start + pos // PAGE, pos


def write(chip, side, data):
    for page, pos in _pages(side, len(data)):
        part = data[pos:pos + PAGE].ljust(PAGE, b'\0')
        chip.put(page, part, 'pack.half' if not pos else None)


def read(chip, side, size):
    data = bytearray()
    for page, pos in _pages(side, size):
        data.extend(chip.read(page)[:size - pos])
    return bytes(data)
