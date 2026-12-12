from tempfile import TemporaryDirectory
from . import Press, usage
from .power import interrupt
from .samples import stripe


def describe(view):
    codes = ','.join(map(str, view.codes[17:20]))
    return f'三点={codes} 最长={view.longest} {view.decision}'


def accident(root):
    count, (old, live) = interrupt(root, 'overlap', 'pack.half')
    print(f'压实暂停 写入={count} P通过后旧读点', describe(old))
    print('P通过后新读点', describe(live))
    with Press(root) as p:
        cold = p.snapshot()
        print(f'压实中强停 原目录重开 在晾={len(cold.pending)} 保持内存={usage(root)}字节')
        print('接班读点', describe(cold))
    return old, live, cold


def main():
    with TemporaryDirectory() as root:
        with Press(root) as p:
            p.install(stripe(240))
        for point, name in [('wal.half', '温补半页强停'), ('wal.committed', '温补确认后失答强停')]:
            count, _ = interrupt(root, 'heat', point)
            with Press(root) as p:
                print(f'{name} 写入={count} 重开', describe(p.snapshot()))
    with TemporaryDirectory() as root:
        accident(root)


if __name__ == '__main__':
    main()
