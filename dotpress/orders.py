from dataclasses import dataclass
from .rack import label
from .values import vector


@dataclass(frozen=True)
class Order:
    kind: str
    ticket: str = ''
    data: bytes = b''


def install(codes):
    return Order('install', data=vector(codes, 0, 255))


def heat(delta):
    return Order('heat', data=vector(delta, -128, 127))


def trial(name, delta):
    return Order('trial', label(name), vector(delta, -128, 127))


def rule(name, passed):
    if type(passed) is not bool:
        raise ValueError('裁决无效')
    return Order('pass' if passed else 'fail', label(name))
