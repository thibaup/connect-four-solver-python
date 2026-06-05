from board import Board
from solver import Solver
import time

def main():
    while True:
        board = Board()

        position = input("What is the position?   ")
        for move in position:
            board.make_move(int(move)-1, board.possible_moves())
            board.change_player()

        if board.player == 1:
            board.aiPosition, board.humanPosition = board.humanPosition, board.aiPosition
            board.change_player()

        board.print_board()

        start = time.time()
        solver = Solver(board)
        print(solver.solve(False))
        end = time.time()

        print(f"Time taken: {end - start}, nodes: {solver.nodes}, nps: {solver.nodes / max((end - start), 0.001)}" )
    
if __name__ == "__main__":
    main()