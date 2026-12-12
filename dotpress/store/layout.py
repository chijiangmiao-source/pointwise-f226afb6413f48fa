PAGE = 4096
LIMIT = 1 << 20
PAGES = LIMIT // PAGE
BANK_SIZE = 104
BODY_MAX = (BANK_SIZE - 1) * PAGE
LOG_START = 2 * BANK_SIZE
CAPACITY = (PAGES - LOG_START) // 2


def bank_start(side):
    if side not in (0, 1):
        raise ValueError('无效区号')
    return side * BANK_SIZE


def slot(sequence):
    if sequence < 1:
        raise ValueError('无效日志号')
    return LOG_START + ((sequence - 1) % CAPACITY) * 2


def offset(page):
    if not 0 <= page < PAGES:
        raise ValueError('越出保持内存')
    return page * PAGE
