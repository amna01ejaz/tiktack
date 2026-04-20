"""
Tic-Tac-Toe Game with Tkinter
==============================
OOP Assignment Implementation — Real Python tutorial style.

OOP Concepts Used:
  - Classes:       Player, Move, TicTacToeGame, TicTacToeBoard, NameEntryScreen
  - Objects:       instances of each class used throughout
  - Constructors:  __init__ in every class
  - Methods:       instance methods for logic and UI updates
  - Encapsulation: game logic is 100% separate from GUI code
  - Object interaction: Board calls Game methods; Game uses Player & Move objects

Modifications Added (beyond tutorial):
  1. Score counter per player  (persists across rounds)
  2. Player name entry screen  (shown before game starts)
  3. New Round / Restart button
  4. Color-coded cells          (X = blue, O = red)
  5. Draw counter
"""

import tkinter as tk
from tkinter import font
from itertools import cycle
from dataclasses import dataclass
from typing import NamedTuple


# ─────────────────────────────────────────────────────────────────────────────
#  DATA CLASSES  — pure Python, no Tkinter
# ─────────────────────────────────────────────────────────────────────────────

class Player(NamedTuple):
    """Immutable value object representing one player."""
    label: str   # "X" or "O"
    color: str   # Tkinter color for this player's moves
    name:  str = "Player"


@dataclass
class Move:
    """Represents a single board move."""
    row:   int
    col:   int
    label: str = ""   # filled in when a player claims the cell


# ─────────────────────────────────────────────────────────────────────────────
#  CONSTANTS
# ─────────────────────────────────────────────────────────────────────────────

BOARD_SIZE = 3

WINNING_COMBOS = [
    # rows
    [(0,0),(0,1),(0,2)],
    [(1,0),(1,1),(1,2)],
    [(2,0),(2,1),(2,2)],
    # columns
    [(0,0),(1,0),(2,0)],
    [(0,1),(1,1),(2,1)],
    [(0,2),(1,2),(2,2)],
    # diagonals
    [(0,0),(1,1),(2,2)],
    [(0,2),(1,1),(2,0)],
]


# ─────────────────────────────────────────────────────────────────────────────
#  GAME LOGIC CLASS  — no GUI code here
# ─────────────────────────────────────────────────────────────────────────────

class TicTacToeGame:
    """
    All game rules live here.
    The GUI class calls these methods but never touches _current_moves directly.
    This is the "separation of concerns" pattern stressed in the tutorial.
    """

    def __init__(self, players, board_size=BOARD_SIZE):
        self._players_tuple = players          # kept for reset
        self._players       = cycle(players)   # infinite alternating iterator
        self.board_size     = board_size
        self.current_player = next(self._players)
        self.winner_combo   = []
        self._current_moves = []
        self._has_winner    = False
        self.scores         = {p.label: 0 for p in players}
        self.draws          = 0
        self._setup_board()

    # ── Private helpers ──────────────────────

    def _setup_board(self):
        """Fill the board with blank Move objects."""
        self._current_moves = [
            [Move(row, col) for col in range(self.board_size)]
            for row in range(self.board_size)
        ]
        self._has_winner  = False
        self.winner_combo = []

    # ── Public API used by the GUI ───────────

    def is_valid_move(self, move: Move) -> bool:
        """Return True when the cell has not been claimed yet."""
        return self._current_moves[move.row][move.col].label == ""

    def process_move(self, move: Move):
        """Record the move; check for a winner afterwards."""
        self._current_moves[move.row][move.col] = move
        for combo in WINNING_COMBOS:
            labels = {self._current_moves[r][c].label for r, c in combo}
            if len(labels) == 1 and "" not in labels:
                self._has_winner  = True
                self.winner_combo = combo
                self.scores[self.current_player.label] += 1
                break

    def has_winner(self) -> bool:
        return self._has_winner

    def is_tied(self) -> bool:
        all_played = all(
            move.label
            for row in self._current_moves
            for move in row
        )
        return not self._has_winner and all_played

    def toggle_player(self):
        """Advance to the next player."""
        self.current_player = next(self._players)

    def reset_game(self):
        """Clear the board for a new round.  Scores are kept."""
        self._players       = cycle(self._players_tuple)
        self.current_player = next(self._players)
        self._setup_board()


# ─────────────────────────────────────────────────────────────────────────────
#  NAME ENTRY DIALOG
# ─────────────────────────────────────────────────────────────────────────────

class NameEntryScreen(tk.Toplevel):
    """
    Modal dialog shown before the game window opens.
    Collects both players' names.
    OOP concept: inherits from tk.Toplevel
    """

    def __init__(self, parent):
        super().__init__(parent)
        self.title("Welcome")
        self.resizable(False, False)
        self.grab_set()                   # make this modal
        self.configure(bg="#1E1E2E")
        self.name_x = tk.StringVar(value="Alice")
        self.name_o = tk.StringVar(value="Bob")
        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self.destroy)

    def _build_ui(self):
        tf = font.Font(size=16, weight="bold")
        lf = font.Font(size=11)

        tk.Label(self, text="🎮  Tic-Tac-Toe", font=tf,
                 bg="#1E1E2E", fg="#89B4FA").pack(pady=(20, 4))
        tk.Label(self, text="Enter player names to start",
                 font=lf, bg="#1E1E2E", fg="#A6ADC8").pack(pady=(0, 16))

        frame = tk.Frame(self, bg="#1E1E2E")
        frame.pack(padx=30)

        # Player X row
        tk.Label(frame, text="Player X:", font=lf,
                 bg="#1E1E2E", fg="#4A90D9").grid(row=0, column=0, sticky="e", pady=6)
        tk.Entry(frame, textvariable=self.name_x, font=lf, width=16,
                 bg="#313244", fg="#CDD6F4", insertbackground="white",
                 relief="flat", bd=4).grid(row=0, column=1, padx=8, pady=6)

        # Player O row
        tk.Label(frame, text="Player O:", font=lf,
                 bg="#1E1E2E", fg="#E05C5C").grid(row=1, column=0, sticky="e", pady=6)
        tk.Entry(frame, textvariable=self.name_o, font=lf, width=16,
                 bg="#313244", fg="#CDD6F4", insertbackground="white",
                 relief="flat", bd=4).grid(row=1, column=1, padx=8, pady=6)

        tk.Button(self, text="▶  Start Game", font=lf,
                  bg="#89B4FA", fg="#1E1E2E", relief="flat",
                  padx=16, pady=8, cursor="hand2",
                  command=self.destroy).pack(pady=20)

    def get_names(self):
        nx = self.name_x.get().strip() or "Player X"
        no = self.name_o.get().strip() or "Player O"
        return nx, no


# ─────────────────────────────────────────────────────────────────────────────
#  BOARD / GUI CLASS
# ─────────────────────────────────────────────────────────────────────────────

class TicTacToeBoard(tk.Tk):
    """
    Manages the Tkinter window and all widgets.
    Delegates every rule decision to TicTacToeGame.
    OOP concept: inherits from tk.Tk; interacts with TicTacToeGame object.
    """

    def __init__(self, game: TicTacToeGame, player_names: tuple):
        super().__init__()
        self._game = game
        self._player_names = {"X": player_names[0], "O": player_names[1]}
        self.title("Tic-Tac-Toe")
        self.resizable(False, False)
        self.configure(bg="#1E1E2E")
        self._cells: dict = {}
        self._create_display()
        self._create_grid()
        self._create_score_panel()

    # ── UI Construction ──────────────────────────────────────────────────────

    def _create_display(self):
        """Top status bar showing whose turn it is."""
        frame = tk.Frame(self, bg="#1E1E2E")
        frame.pack(fill=tk.X)
        df = font.Font(size=13, weight="bold")
        p = self._game.current_player
        self.display = tk.Label(
            frame,
            text=f"{self._player_names[p.label]}'s turn  ({p.label})",
            font=df, bg="#1E1E2E", fg="#CDD6F4", pady=12,
        )
        self.display.pack()

    def _create_grid(self):
        """3×3 grid of clickable buttons."""
        frame = tk.Frame(self, bg="#1E1E2E")
        frame.pack(padx=12, pady=4)
        bf = font.Font(size=38, weight="bold")
        for row in range(self._game.board_size):
            for col in range(self._game.board_size):
                btn = tk.Button(
                    frame, text="", font=bf,
                    width=3, height=1,
                    relief="flat", bg="#313244", fg="#CDD6F4",
                    activebackground="#45475A", cursor="hand2",
                    command=lambda r=row, c=col: self._handle_click(r, c),
                )
                btn.grid(row=row, column=col, padx=5, pady=5)
                self._cells[(row, col)] = btn

    def _create_score_panel(self):
        """Bottom panel: score counters + New Round button."""
        panel = tk.Frame(self, bg="#181825")
        panel.pack(fill=tk.X, pady=(8, 0))
        sf = font.Font(size=12, weight="bold")
        lf = font.Font(size=10)

        self._score_x_var = tk.StringVar(value="0")
        self._score_o_var = tk.StringVar(value="0")
        self._draws_var   = tk.StringVar(value="0")

        name_x = self._player_names["X"]
        name_o = self._player_names["O"]

        # Scores row
        tk.Label(panel, text=f"{name_x} (X)", font=lf,
                 bg="#181825", fg="#4A90D9").grid(row=0, column=0, padx=12, pady=6)
        tk.Label(panel, textvariable=self._score_x_var, font=sf,
                 bg="#181825", fg="#4A90D9").grid(row=0, column=1)

        tk.Label(panel, text="Draws", font=lf,
                 bg="#181825", fg="#A6ADC8").grid(row=0, column=2, padx=12)
        tk.Label(panel, textvariable=self._draws_var, font=sf,
                 bg="#181825", fg="#A6ADC8").grid(row=0, column=3)

        tk.Label(panel, text=f"{name_o} (O)", font=lf,
                 bg="#181825", fg="#E05C5C").grid(row=0, column=4, padx=12)
        tk.Label(panel, textvariable=self._score_o_var, font=sf,
                 bg="#181825", fg="#E05C5C").grid(row=0, column=5)

        # New Round button
        tk.Button(
            panel, text="🔄  New Round", font=lf,
            bg="#89B4FA", fg="#1E1E2E", relief="flat",
            padx=14, pady=6, cursor="hand2",
            command=self._restart_game,
        ).grid(row=1, column=0, columnspan=6, pady=10)

    # ── Event Handling ───────────────────────────────────────────────────────

    def _handle_click(self, row: int, col: int):
        """Called when any board cell is clicked."""
        move = Move(row, col, self._game.current_player.label)
        if not self._game.is_valid_move(move):
            return                          # cell already taken — ignore click

        self._game.process_move(move)
        self._update_button(move)

        if self._game.has_winner():
            self._highlight_winner()
            name  = self._player_names[self._game.current_player.label]
            color = self._game.current_player.color
            self._update_display(f"🎉  {name} wins!", color=color)
            self._update_scores()
            self._disable_board()

        elif self._game.is_tied():
            self._game.draws += 1
            self._update_display("It's a draw! 🤝", color="#F9E2AF")
            self._update_scores()
            self._disable_board()

        else:
            self._game.toggle_player()
            p = self._game.current_player
            self._update_display(
                f"{self._player_names[p.label]}'s turn  ({p.label})"
            )

    # ── Helper Methods ───────────────────────────────────────────────────────

    def _update_button(self, move: Move):
        color = self._game.current_player.color
        btn   = self._cells[(move.row, move.col)]
        btn.config(text=move.label, fg=color,
                   state="disabled", disabledforeground=color)

    def _highlight_winner(self):
        for r, c in self._game.winner_combo:
            self._cells[(r, c)].config(bg="#A6E3A1")

    def _update_display(self, msg: str, color: str = "#CDD6F4"):
        self.display.config(text=msg, fg=color)

    def _disable_board(self):
        for btn in self._cells.values():
            btn.config(state="disabled")

    def _update_scores(self):
        self._score_x_var.set(str(self._game.scores["X"]))
        self._score_o_var.set(str(self._game.scores["O"]))
        self._draws_var.set(str(self._game.draws))

    def _restart_game(self):
        """Reset board for a new round; keep the score totals."""
        self._game.reset_game()
        for btn in self._cells.values():
            btn.config(text="", bg="#313244", state="normal",
                       fg="#CDD6F4", disabledforeground="#CDD6F4")
        p = self._game.current_player
        self._update_display(
            f"{self._player_names[p.label]}'s turn  ({p.label})"
        )


# ─────────────────────────────────────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────────────────────────────────────

def main():
    # 1. Show the name-entry dialog first
    root = tk.Tk()
    root.withdraw()                    # hide blank root during dialog
    dialog = NameEntryScreen(root)
    root.wait_window(dialog)
    name_x, name_o = dialog.get_names()
    root.destroy()

    # 2. Build game objects with chosen names
    players = (
        Player(label="X", color="#4A90D9", name=name_x),
        Player(label="O", color="#E05C5C", name=name_o),
    )
    game  = TicTacToeGame(players=players)
    board = TicTacToeBoard(game, player_names=(name_x, name_o))

    # 3. Start the GUI event loop
    board.mainloop()


if __name__ == "__main__":
    main()