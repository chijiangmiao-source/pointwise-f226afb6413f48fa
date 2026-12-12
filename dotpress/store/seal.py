from dataclasses import dataclass
from struct import Struct
from zlib import crc32
from .layout import PAGE

_HEADER = Struct('<4sQQIIH')
_END = Struct('<QI')


@dataclass(frozen=True)
class Seal:
    serial: int
    cut: int
    size: int
    checksum: int
    extra: bytes

    def matches(self, data):
        return self.size == len(data) and self.checksum == crc32(data)


def encode(tag, serial, cut, data, extra=b''):
    head = _HEADER.pack(tag, serial, cut, len(data), crc32(data), len(extra))
    block = (head + extra).ljust(PAGE - _END.size, b'\0')
    if len(block) + _END.size != PAGE:
        raise ValueError('封签过长')
    return block + _END.pack(serial, crc32(block))


def decode(tag, page):
    block = page[:-_END.size]
    end, check = _END.unpack_from(page, len(block))
    if crc32(block) != check:
        return None
    kind, serial, cut, size, digest, n = _HEADER.unpack_from(block)
    if kind != tag or serial != end or n > len(block) - _HEADER.size:
        return None
    return Seal(serial, cut, size, digest, block[_HEADER.size:_HEADER.size + n])
