import time
import os
from board import Board
from solver import Solver


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    tests_dir = os.path.join(script_dir, "tests")

    filename = input("Enter test filename (in tests/): ")

    candidates = [filename]
    if not filename.endswith(".txt"):
        candidates.append(filename + ".txt")

    path = None
    for name in candidates:
        p = os.path.join(tests_dir, name)
        if os.path.isfile(p):
            path = p
            break

    if path is None:
        print(f"File not found in '{tests_dir}': tried {candidates}")
        print("Available test files:")
        try:
            for f in os.listdir(tests_dir):
                print("  ", f)
        except FileNotFoundError:
            print(f"  (directory '{tests_dir}' not found)")
        return

    total = 0
    correct = 0
    total_nodes = 0
    times = []

    weak = False

    with open(path) as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) != 2:
                continue
            position_str, expected_str = parts
            try:
                expected = int(expected_str)
            except ValueError:
                continue

            board = Board()
            for move_char in position_str:
                col = int(move_char) - 1
                board.make_move(col, board.possible_moves())
                board.change_player()

            if board.player == 1:
                board.aiPosition, board.humanPosition = board.humanPosition, board.aiPosition
                board.change_player()

            solver = Solver(board)
            start = time.perf_counter()
            result = solver.solve(weak)
            elapsed = time.perf_counter() - start
            nodes = solver.nodes

            total += 1
            times.append(elapsed)
            print(f"Test {total}: {position_str} -> {result} (expected: {expected}) nodes: {nodes} time: {elapsed:.6f}s")
            total_nodes += nodes
            if result == expected or (weak and ((expected >= 0 and result >= 0) or (expected < 0 and result < 0))):
                correct += 1
            else:
                raise Exception(f"Test {total} failed: expected {expected}, got {result}")

    if total == 0:
        print("No valid tests found in file.")
        return

    avg_time = sum(times) / total
    avg_nodes = total_nodes / total
    total_time = sum(times)
    nps = total_nodes / total_time if total_time > 0 else 0

    print(f"Tests run: {total}")
    print(f"Correct: {correct}")
    print(f"Accuracy: {correct/total*100:.2f}%")
    print(f"Average time per test: {avg_time:.6f} seconds")
    print(f"Average nodes per test: {avg_nodes:.2f}")
    print(f"Nodes per second (NPS): {nps:.2f}")


if __name__ == "__main__":
    main()