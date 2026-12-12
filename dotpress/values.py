POINTS = 4096


def vector(values, low, high):
    seq = tuple(values)
    if len(seq) != POINTS or any(type(n) is not int or not low <= n <= high for n in seq):
        raise ValueError('校调向量无效')
    return bytes(n & 255 for n in seq)


def move(codes, delta):
    return bytes(max(0, min(255, c + d)) for c, d in zip(codes, memoryview(delta).cast('b')))


def difference(before, after):
    return bytes((b - a) & 255 for a, b in zip(before, after))
