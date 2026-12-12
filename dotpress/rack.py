import re

SLOTS = 12


def label(name):
    if not isinstance(name, str) or not re.fullmatch(r'[a-zA-Z0-9_-]{1,24}', name):
        raise ValueError('票号无效')
    return name


def hang(rack, name, data):
    if name in rack:
        raise ValueError('重复挂票')
    if len(rack) >= SLOTS:
        raise ValueError('晾样位已满')
    rack[name] = data


def take(rack, name):
    if name not in rack:
        raise ValueError('票不在晾')
    return rack.pop(name)
