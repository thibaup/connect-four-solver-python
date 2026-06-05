class Board:
    __slots__ = (
        "rows",
        "columns",
        "aiPosition",
        "humanPosition",
        "player",
        "moveNumber",
        "size",
        "height1",
        "bottom_mask",
        "board_mask",
        "COLUMN_MASKS",
        "TOP_MASKS",
    )

    IMMEDIATE_WIN = "W"

    def __init__(self, rows=6, columns=7, player=1):
        self.rows = rows
        self.columns = columns
        self.aiPosition = 0
        self.humanPosition = 0
        self.player = player
        self.moveNumber = 0
        self.size = rows * columns

        height1 = rows + 1
        self.height1 = height1

        bottom_mask = 0
        for col in range(columns):
            bottom_mask |= 1 << (col * height1)

        self.bottom_mask = bottom_mask
        self.board_mask = bottom_mask * ((1 << rows) - 1)
        self.COLUMN_MASKS = [((1 << rows) - 1) << (col * height1) for col in range(columns)]
        self.TOP_MASKS = [1 << ((rows - 1) + col * height1) for col in range(columns)]

    @property
    def currentPosition(self):
        return self.humanPosition if self.player == 1 else self.aiPosition

    @property
    def opponentPosition(self):
        return self.aiPosition if self.player == 1 else self.humanPosition

    @property
    def mask(self):
        return self.aiPosition | self.humanPosition

    @property
    def key(self):
        return self.currentPosition + (self.aiPosition | self.humanPosition)

    def change_player(self):
        self.player = 3 - self.player

    def possible_moves(self):
        return ((self.aiPosition | self.humanPosition) + self.bottom_mask) & self.board_mask

    def play(self, col_mask):
        self.moveNumber += 1
        if self.player == 1:
            self.humanPosition |= col_mask
        else:
            self.aiPosition |= col_mask

    def undo(self, col_mask):
        self.moveNumber -= 1
        if self.player == 1:
            self.humanPosition &= ~col_mask
        else:
            self.aiPosition &= ~col_mask

    def canPlay(self, col):
        return ((self.aiPosition | self.humanPosition) & self.TOP_MASKS[col]) == 0

    def make_move(self, col, possible_moves):
        self.play(possible_moves & self.COLUMN_MASKS[col])

    def undo_move(self, col, possible_moves):
        self.undo(possible_moves & self.COLUMN_MASKS[col])

    def compute_winning_position(self, position, mask):
        inv_mask = self.board_mask ^ mask

        result = (position << 1) & (position << 2) & (position << 3)

        p = (position << 7) & (position << 14)
        result |= p & (position << 21)
        result |= p & (position >> 7)
        shifted_p = p >> 21
        result |= shifted_p & (position << 7)
        result |= shifted_p & (position >> 21)

        p = (position << 6) & (position << 12)
        result |= p & (position << 18)
        result |= p & (position >> 6)
        shifted_p = p >> 18
        result |= shifted_p & (position << 6)
        result |= shifted_p & (position >> 18)

        p = (position << 8) & (position << 16)
        result |= p & (position << 24)
        result |= p & (position >> 8)
        shifted_p = p >> 24
        result |= shifted_p & (position << 8)
        result |= shifted_p & (position >> 24)

        return result & inv_mask

    def winning_position(self):
        position = self.humanPosition if self.player == 1 else self.aiPosition
        return self.compute_winning_position(position, self.aiPosition | self.humanPosition)

    def opponent_winning_position(self):
        position = self.aiPosition if self.player == 1 else self.humanPosition
        return self.compute_winning_position(position, self.aiPosition | self.humanPosition)

    def can_win_next(self, possible=None):
        if possible is None:
            possible = self.possible_moves()
        return self.winning_position() & possible

    def popcount(self, mask):
        return mask.bit_count()

    def move_score(self, move):
        occupied = self.aiPosition | self.humanPosition | move
        position = self.humanPosition if self.player == 1 else self.aiPosition
        return self.compute_winning_position(position | move, occupied).bit_count()

    def possible_non_losing_moves(self, possible_mask=None):
        if possible_mask is None:
            possible_mask = self.possible_moves()

        opponent_win = self.opponent_winning_position()
        forced_moves = possible_mask & opponent_win
        if forced_moves:
            if forced_moves & (forced_moves - 1):
                return 0
            possible_mask = forced_moves

        return possible_mask & ~(opponent_win >> 1)

    def check_win(self):
        position = self.aiPosition if self.player == 1 else self.humanPosition

        aligned = position & (position >> 7)
        if aligned & (aligned >> 14):
            return True

        aligned = position & (position >> 6)
        if aligned & (aligned >> 12):
            return True

        aligned = position & (position >> 8)
        if aligned & (aligned >> 16):
            return True

        aligned = position & (position >> 1)
        return bool(aligned & (aligned >> 2))

    def check_draw(self):
        return self.moveNumber == self.size

    def print_board(self):
        height1 = self.height1
        top_row = self.rows - 1
        for row in range(self.rows):
            print("|", end="")
            for col in range(self.columns):
                mask = 1 << ((top_row - row) + col * height1)
                if self.humanPosition & mask:
                    print("X|", end="")
                elif self.aiPosition & mask:
                    print("O|", end="")
                else:
                    print(" |", end="")
            print()
