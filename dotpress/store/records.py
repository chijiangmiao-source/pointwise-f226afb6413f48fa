from ..orders import Order
from ..rack import label
from .layout import PAGE
from . import seal

KINDS = ('install', 'heat', 'trial', 'pass', 'fail')


def pack(sequence, item):
    body = item.data or bytes(PAGE)
    header = bytes([KINDS.index(item.kind)]) + item.ticket.encode('ascii')
    return body, seal.encode(b'DPW1', sequence, 0, body, header)


def unpack(sequence, body, mark):
    record = seal.decode(b'DPW1', mark)
    if record is None or record.serial != sequence or not record.matches(body):
        return None
    if not record.extra or record.extra[0] >= len(KINDS):
        raise OSError('无法识别的校调记录')
    kind = KINDS[record.extra[0]]
    ticket = record.extra[1:].decode('ascii')
    if kind in ('trial', 'pass', 'fail'):
        label(ticket)
    return Order(kind, ticket, b'' if kind in ('pass', 'fail') else body)
