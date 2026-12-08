#!/usr/bin/env python3
"""Checkers (Draughts) — you play the red pieces against the computer.

Rules: pieces move one square diagonally forward onto dark squares.
Capture by jumping over an enemy piece (jumps are mandatory when
available). Reach the far row to become a King, which moves
diagonally in both directions. Capture all enemy pieces to win.
Enter moves like 'c3 d4' (from-square to-square). 'q' quits.
"""
import random

EMPTY, YOU, CPU = ".", "r", "b"
KING_YOU, KING_CPU = "R", "B"


def new_board():
    board = [[EMPTY] * 8 for _ in range(8)]
    for r in range(3):
        for c in range(8):
            if (r + c) % 2 == 1:
                board[r][c] = CPU
    for r in range(5, 8):
        for c in range(8):
            if (r + c) % 2 == 1:
                board[r][c] = YOU
    return board


def parse(square):
    if len(square) != 2 or square[0] not in "abcdefgh" or square[1] not in "12345678":
        return None
    return 8 - int(square[1]), "abcdefgh".index(square[0])


def square_name(r, c):
    return f"{'abcdefgh'[c]}{8 - r}"


def piece_owner(p):
    if p in (YOU, KING_YOU):
        return "you"
    if p in (CPU, KING_CPU):
        return "cpu"
    return None


def is_king(p):
    return p in (KING_YOU, KING_CPU)


def moves_for(board, r, c, captures_only=False):
    piece = board[r][c]
    owner = piece_owner(piece)
    dirs = [(-1, -1), (-1, 1), (1, -1), (1, 1)] if is_king(piece) else (
        [(-1, -1), (-1, 1)] if owner == "you" else [(1, -1), (1, 1)])
    jumps, steps = [], []
    for dr, dc in dirs:
        nr, nc = r + dr, c + dc
        if 0 <= nr < 8 and 0 <= nc < 8:
            if board[nr][nc] == EMPTY:
                steps.append((nr, nc))
            elif piece_owner(board[nr][nc]) not in (None, owner):
                jr, jc = r + 2 * dr, c + 2 * dc
                if 0 <= jr < 8 and 0 <= jc < 8 and board[jr][jc] == EMPTY:
                    jumps.append((jr, jc))
    return jumps if captures_only else (jumps + steps)


def all_moves(board, owner):
    jumps, steps = [], []
    for r in range(8):
        for c in range(8):
            if piece_owner(board[r][c]) == owner:
                for dest in moves_for(board, r, c, captures_only=True):
                    jumps.append(((r, c), dest))
                for dest in moves_for(board, r, c):
                    if dest not in moves_for(board, r, c, captures_only=True):
                        steps.append(((r, c), dest))
    return jumps if jumps else steps  # jumps are mandatory


def apply_move(board, src, dst):
    r, c = src
    piece = board[r][c]
    board[r][c] = EMPTY
    if abs(dst[0] - r) == 2:
        board[(r + dst[0]) // 2][(c + dst[1]) // 2] = EMPTY
    if piece == YOU and dst[0] == 0:
        piece = KING_YOU
    if piece == CPU and dst[0] == 7:
        piece = KING_CPU
    board[dst[0]][dst[1]] = piece
    return abs(dst[0] - r) == 2


def count(board, owner):
    return sum(1 for row in board for p in row if piece_owner(p) == owner)


def display(board):
    print("\n   a b c d e f g h")
    for r in range(8):
        print(f" {8 - r} " + " ".join(board[r]) + f"  {8 - r}")
    print("   a b c d e f g h")
    print("You: r (R = King)   Computer: b (B = King)")


def main():
    print("=== Checkers ===")
    print("Move like 'c3 d4'. Jumps are mandatory. Capture all enemy pieces to win.")
    board = new_board()
    turn = "you"
    while True:
        display(board)
        print(f"You: {count(board, 'you')} pieces | Computer: {count(board, 'cpu')} pieces")
        if count(board, "cpu") == 0:
            print("🎉 YOU WIN — you captured every computer piece!")
            break
        if count(board, "you") == 0:
            print("Computer wins — all your pieces were captured.")
            break
        legal = all_moves(board, turn)
        if not legal:
            print("You win!" if turn == "cpu" else "Computer wins — you have no legal moves.")
            break
        if turn == "you":
            print("Legal moves: " + ", ".join(f"{square_name(*s)}->{square_name(*d)}" for s, d in legal))
            try:
                raw = input("Your move (e.g. c3 d4) or 'q': ").strip().lower()
            except (EOFError, KeyboardInterrupt):
                print("\nThanks for playing!")
                break
            if raw == "q":
                print("Thanks for playing!")
                break
            parts = raw.split()
            if len(parts) != 2:
                print("Enter two squares, e.g. 'c3 d4'.")
                continue
            src, dst = parse(parts[0]), parse(parts[1])
            if src is None or dst is None or (src, dst) not in legal:
                print("Illegal move — pick one from the legal list.")
                continue
            jumped = apply_move(board, src, dst)
            print(f"You moved {parts[0]} -> {parts[1]}" + (" (capture!)" if jumped else ""))
            # Allow chained jumps for the same piece.
            while jumped:
                extra = [d for (s, d) in all_moves(board, "you")
                         if s == dst and abs(d[0] - dst[0]) == 2]
                if not extra:
                    break
                print(f"Chain jump available: {square_name(*dst)} -> " +
                      ", ".join(square_name(*d) for d in extra))
                try:
                    nxt = input("Jump to (or Enter to stop): ").strip().lower()
                except (EOFError, KeyboardInterrupt):
                    nxt = ""
                if not nxt:
                    break
                dest = parse(nxt)
                if dest in extra:
                    jumped = apply_move(board, dst, dest)
                    dst = dest
                    print(f"You jumped to {nxt}!")
                else:
                    print("Stopping the chain.")
                    break
            turn = "cpu"
        else:
            src, dst = random.choice(legal)
            jumped = apply_move(board, src, dst)
            print(f"Computer moves {square_name(*src)} -> {square_name(*dst)}" +
                  (" (capture!)" if jumped else ""))
            turn = "you"


if __name__ == "__main__":
    main()
