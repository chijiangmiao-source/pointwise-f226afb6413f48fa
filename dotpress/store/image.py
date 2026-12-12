from dataclasses import dataclass
from ..rack import SLOTS, hang, label
from ..values import POINTS


@dataclass(frozen=True)
class Image:
    codes: bytes = None
    tickets: tuple = ()


def dump(image):
    if image.codes is None:
        return b'EMPTY'
    if len(image.codes) != POINTS or len(image.tickets) > SLOTS:
        raise ValueError('校准图无效')
    body = bytearray(b'DPI1' + bytes([len(image.tickets)]) + image.codes)
    for name, delta in image.tickets:
        if len(delta) != POINTS:
            raise ValueError('试调长度无效')
        body.extend(label(name).encode('ascii').ljust(24, b'\0'))
        body.extend(delta)
    return bytes(body)


def load(data):
    if data == b'EMPTY':
        return Image()
    if data[:4] != b'DPI1' or len(data) < 5:
        raise OSError('无法识别校准图')
    count = data[4]
    pos = 5 + POINTS
    if count > SLOTS or len(data) != pos + count * (24 + POINTS):
        raise OSError('校准图长度异常')
    rack = {}
    for _ in range(count):
        name = data[pos:pos + 24].rstrip(b'\0').decode('ascii')
        pos += 24
        hang(rack, label(name), data[pos:pos + POINTS])
        pos += POINTS
    return Image(data[5:5 + POINTS], tuple(rack.items()))
