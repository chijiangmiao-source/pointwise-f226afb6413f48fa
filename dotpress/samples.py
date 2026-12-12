def stripe(value):
    a = [0] * 4096
    a[17:20] = [value] * 3
    return a


def drying(p, reverse=False):
    p.install(stripe(240))
    p.trial('P', stripe(40))
    if reverse:
        p.heat(stripe(-10))
    p.trial('Q', stripe(10))
    if not reverse:
        p.heat(stripe(-10))
    p.rule('Q', True)
