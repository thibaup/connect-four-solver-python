class TranspositionTable:
    __slots__ = ("table",)

    def __init__(self):
        self.table = {}

    def store(self, key, value, flag, best_move):
        self.table[key] = (value, flag, best_move)

    def retrieve(self, key):
        return self.table.get(key)

    def clear(self):
        self.table.clear()
