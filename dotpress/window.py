from .values import move


class Window:
    def __init__(self, codes, rack):
        self.start = codes
        self.lines = [(key, value) for key, value in rack.items()]
        self.visible = codes

    def push(self, item, pending):
        if item.kind == 'install':
            self.visible = item.data
        elif item.kind == 'heat':
            self.visible = move(self.visible, item.data)
            if pending:
                self.lines.append(('', item.data))
        elif item.kind == 'trial':
            self.lines.append((item.ticket, item.data))
        else:
            replacement = []
            for key, data in self.lines:
                if key == item.ticket:
                    if item.kind == 'pass':
                        replacement.append(('', data))
                else:
                    replacement.append((key, data))
            self.lines = replacement
            current = self.start
            for key, data in self.lines:
                if not key:
                    current = move(current, data)
            self.visible = current
        if not pending:
            self.start = self.visible
            self.lines.clear()
