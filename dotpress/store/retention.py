from pathlib import Path
import os
from .layout import LIMIT


def usage(root):
    return sum(p.stat().st_size for p in Path(root).rglob('*') if p.is_file())


def provision(root):
    root = Path(root)
    root.mkdir(parents=True, exist_ok=True)
    path = root / 'board.nv'
    fd = os.open(path, os.O_RDWR | os.O_CREAT, 0o600)
    try:
        size = os.fstat(fd).st_size
        if not size:
            os.ftruncate(fd, LIMIT)
            os.fsync(fd)
        if os.fstat(fd).st_size != LIMIT or usage(root) > LIMIT:
            raise OSError('保持内存尺寸异常')
        return fd
    except BaseException:
        os.close(fd)
        raise
