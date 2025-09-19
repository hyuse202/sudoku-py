"""
Enhanced Sudoku Game with modern UI, animations, and improved architecture.
"""
import tkinter as tk
from tkinter import messagebox
import time
import json
import os
import base64
import zlib
from copy import deepcopy
from typing import Dict, Any

# Import our custom components
from components.sudoku_board import SudokuBoard
from components.control_panel import ControlPanel
from utils.sudoku_engine import SudokuEngine
from themes.theme_manager import theme_manager
from utils.sound_manager import sound_manager
from utils.animations import animation_manager


class EnhancedSudokuGame(tk.Tk):
    """Enhanced Sudoku game with modern UI and animations"""

    def __init__(self):
        super().__init__()

        # Window setup
        self.title("Enhanced Sudoku Game")
        self.geometry("1000x700")
        self.minsize(900, 600)
        self.configure(bg=theme_manager.get_theme()["bg"])

        # Game state
        self.grid = [[0] * 9 for _ in range(9)]
        self.solution = [[0] * 9 for _ in range(9)]
        self.original_grid = [[0] * 9 for _ in range(9)]
        self.difficulty = "medium"
        self.errors = 0
        self.max_errors = 3
        self.start_time = time.time()
        self.elapsed_time = 0
        self.timer_running = False

        # Game history for undo/redo
        self.history = []
        self.history_index = -1
        self.max_history = 100

        # Statistics
        self.stats_file = "sudoku_stats.json"
        self.stats = self._load_stats()

        # UI setup
        self._setup_ui()
        self._setup_bindings()

        # Start with a new game
        self.new_game()
        self._start_timer()

        # Subscribe to theme changes
        theme_manager.add_observer(self._on_theme_changed)

    def _setup_ui(self):
        """Setup the main UI layout"""
        # Main container with padding
        main_container = tk.Frame(self, bg=theme_manager.get_theme()["bg"])
        main_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Left side - Game board
        board_container = tk.Frame(main_container, bg=theme_manager.get_theme()["bg"])
        board_container.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 20))

        # Game title
        title_label = tk.Label(
            board_container,
            text="Enhanced Sudoku",
            font=("Segoe UI", 24, "bold"),
            bg=theme_manager.get_theme()["bg"],
            fg=theme_manager.get_theme()["text"],
        )
        title_label.pack(pady=(0, 20))

        # Sudoku board
        self.board = SudokuBoard(board_container, on_cell_click=self._on_cell_click)
        self.board.pack(expand=True, anchor=tk.CENTER)

        # Right side - Control panel
        self.control_panel = ControlPanel(
            main_container,
            callbacks={
                "new_game": self.new_game,
                "check": self.check_solution,
                "hint": self.give_hint,
                "solve": self.auto_solve,
                "reset": self.reset_puzzle,
                "undo": self.undo,
                "redo": self.redo,
                "toggle_pencil": self.toggle_pencil_mode,
                "difficulty_changed": self.set_difficulty,
                "export": self.export_puzzle,
                "import": self.import_puzzle,
                "stats": self.show_statistics,
            },
        )
        self.control_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(20, 0))

    def _setup_bindings(self):
        """Setup keyboard bindings"""
        # Bind to all widgets so typing works regardless of which widget has focus
        self.bind_all("<Key>", self._on_key_press)
        self.bind_all("<Control-z>", lambda e: self.undo())
        self.bind_all("<Control-y>", lambda e: self.redo())
        self.bind_all("<Control-n>", lambda e: self.new_game())
        self.bind_all("<F1>", lambda e: self.give_hint())
        self.bind_all("<F5>", lambda e: self.check_solution())

        # Ensure the toplevel can receive focus for key events
        try:
            self.focus_force()
        except Exception:
            self.focus_set()

    def _on_cell_click(self, row: int, col: int):
        """Handle cell click from the board"""
        if not self.board.is_cell_given(row, col):
            self.board.select_cell(row, col)
            # Make sure subsequent typing is captured
            try:
                self.focus_force()
            except Exception:
                self.focus_set()

    def _on_key_press(self, event):
        """Handle keyboard input"""
        selected = self.board.get_selected_cell()
        if not selected:
            return

        row, col = selected

        # Navigation with arrow keys
        if event.keysym == "Up" and row > 0:
            self.board.select_cell(row - 1, col)
        elif event.keysym == "Down" and row < 8:
            self.board.select_cell(row + 1, col)
        elif event.keysym == "Left" and col > 0:
            self.board.select_cell(row, col - 1)
        elif event.keysym == "Right" and col < 8:
            self.board.select_cell(row, col + 1)

        # Number input
        elif getattr(event, "char", "").isdigit() and event.char != "0" and not self.board.is_cell_given(row, col):
            num = int(event.char)
            self._input_number(row, col, num)

        # Delete/Backspace to clear
        elif event.keysym in ["Delete", "BackSpace"] and not self.board.is_cell_given(row, col):
            self._clear_cell(row, col)

    def _input_number(self, row: int, col: int, num: int):
        """Input a number into a cell"""
        if self.control_panel.get_pencil_mode() and self.board.get_cell_value(row, col) == 0:
            # Pencil mark mode
            self.board.toggle_pencil_mark(row, col, num)
            self._add_to_history(("pencil", row, col, num))
        else:
            # Normal input mode
            old_value = self.board.get_cell_value(row, col)
            self.board.set_cell_value(row, col, num)
            self.grid[row][col] = num
            self._add_to_history(("value", row, col, old_value, num))
            self._check_for_errors()

    def _clear_cell(self, row: int, col: int):
        """Clear a cell"""
        old_value = self.board.get_cell_value(row, col)
        if old_value != 0:
            self.board.set_cell_value(row, col, 0)
            self.grid[row][col] = 0
            self._add_to_history(("value", row, col, old_value, 0))
        else:
            self.board.clear_pencil_marks(row, col)
            self._add_to_history(("clear_pencil", row, col))

    def _check_for_errors(self):
        """Check current grid for errors and highlight them"""
        error_cells = []

        for i in range(9):
            for j in range(9):
                if self.grid[i][j] != 0:
                    is_valid = SudokuEngine.is_valid(self.grid, self.grid[i][j], i, j)
                    self.board.set_cell_error(i, j, not is_valid, animate=True)
                    if not is_valid:
                        error_cells.append((i, j))
                else:
                    self.board.set_cell_error(i, j, False, animate=True)

        return error_cells

    def new_game(self):
        """Start a new game"""
        sound_manager.play_new_game()

        # Generate new puzzle
        self.grid, self.solution = SudokuEngine.create_puzzle(self.difficulty)
        self.original_grid = deepcopy(self.grid)

        # Reset game state
        self.errors = 0
        self.start_time = time.time()
        self.timer_running = True
        self.history = []
        self.history_index = -1

        # Load grid into board
        self.board.load_grid(self.grid, self.original_grid, animate=True)
        self.board.clear_selection()

        # Update UI
        self.control_panel.update_errors(self.errors, self.max_errors)

        # Update statistics
        self.stats[self.difficulty]["games_started"] += 1
        self._save_stats()

    def check_solution(self):
        """Check if the current solution is correct"""
        if not SudokuEngine.is_completed(self.grid):
            messagebox.showinfo("Incomplete", "Please fill in all cells before checking.")
            return

        if SudokuEngine.is_solved_correctly(self.grid, self.solution):
            # Game completed successfully!
            self.timer_running = False
            elapsed = int(time.time() - self.start_time)

            # Celebrate with animation
            self._celebrate_completion()

            # Update statistics
            self._update_completion_stats(elapsed)

            messagebox.showinfo(
                "Congratulations!",
                f"You solved the puzzle in {elapsed//60}:{elapsed%60:02d}!\n"
                f"Difficulty: {self.difficulty.capitalize()}\n"
                f"Errors: {self.errors}",
            )
        else:
            # Show errors
            error_cells = self._check_for_errors()
            if error_cells:
                self.errors += 1
                self.control_panel.update_errors(self.errors, self.max_errors)

                # Flash error cells
                self.board.flash_error_cells(error_cells)

                if self.errors >= self.max_errors:
                    self.timer_running = False
                    messagebox.showwarning(
                        "Game Over",
                        f"You've made {self.max_errors} errors. Game Over!",
                    )
                else:
                    messagebox.showwarning(
                        "Errors Found",
                        f"There are errors in your solution. {self.max_errors - self.errors} attempts remaining.",
                    )

    def give_hint(self):
        """Provide a hint by revealing one correct cell"""
        hint = SudokuEngine.get_hint(self.grid, self.solution)
        if hint:
            row, col, value = hint
            self.board.set_cell_value(row, col, value, animate=True)
            self.board.set_cell_hint(row, col, True, animate=True)
            self.grid[row][col] = value

            # Clear hint highlight after a delay
            self.after(2000, lambda: self.board.set_cell_hint(row, col, False, animate=True))

            self._add_to_history(("hint", row, col, value))
        else:
            messagebox.showinfo("No Hints", "The puzzle is already complete!")

    def auto_solve(self):
        """Automatically solve the puzzle"""
        if messagebox.askyesno("Auto Solve", "Are you sure you want to auto-solve the puzzle?"):
            self.timer_running = False

            # Animate the solution
            empty_cells = [(i, j) for i in range(9) for j in range(9) if self.grid[i][j] == 0]

            def fill_next_cell(index):
                if index < len(empty_cells):
                    row, col = empty_cells[index]
                    value = self.solution[row][col]
                    self.board.set_cell_value(row, col, value, animate=True)
                    self.grid[row][col] = value

                    # Schedule next cell
                    self.after(50, lambda: fill_next_cell(index + 1))
                else:
                    # All cells filled
                    sound_manager.play_success()

            if empty_cells:
                fill_next_cell(0)

    def reset_puzzle(self):
        """Reset puzzle to original state"""
        if messagebox.askyesno("Reset Puzzle", "Are you sure you want to reset the puzzle?"):
            self.grid = deepcopy(self.original_grid)
            self.board.load_grid(self.grid, self.original_grid, animate=True)
            self.errors = 0
            self.start_time = time.time()
            self.timer_running = True
            self.history = []
            self.history_index = -1
            self.control_panel.update_errors(self.errors, self.max_errors)

    def undo(self):
        """Undo last action"""
        if self.history_index >= 0:
            action = self.history[self.history_index]

            if action[0] == "value":
                _, row, col, old_value, _ = action
                self.board.set_cell_value(row, col, old_value, animate=True)
                self.grid[row][col] = old_value
            elif action[0] == "pencil":
                _, row, col, num = action
                self.board.toggle_pencil_mark(row, col, num, animate=True)
            elif action[0] == "clear_pencil":
                _, row, col = action
                # Cannot easily restore specific pencil marks
                pass
            elif action[0] == "hint":
                _, row, col, _ = action
                self.board.set_cell_value(row, col, 0, animate=True)
                self.grid[row][col] = 0

            self.history_index -= 1
            self._check_for_errors()

    def redo(self):
        """Redo undone action"""
        if self.history_index < len(self.history) - 1:
            self.history_index += 1
            action = self.history[self.history_index]

            if action[0] == "value":
                _, row, col, _, new_value = action
                self.board.set_cell_value(row, col, new_value, animate=True)
                self.grid[row][col] = new_value
            elif action[0] == "pencil":
                _, row, col, num = action
                self.board.toggle_pencil_mark(row, col, num, animate=True)
            elif action[0] == "clear_pencil":
                _, row, col = action
                self.board.clear_pencil_marks(row, col, animate=True)
            elif action[0] == "hint":
                _, row, col, value = action
                self.board.set_cell_value(row, col, value, animate=True)
                self.grid[row][col] = value

            self._check_for_errors()

    def toggle_pencil_mode(self):
        """Toggle pencil mode"""
        # The control panel handles the state
        pass

    def set_difficulty(self, difficulty: str):
        """Set game difficulty"""
        self.difficulty = difficulty
        # Don't start new game automatically, let user decide

    def export_puzzle(self):
        """Export current puzzle"""
        data = {
            "grid": self.original_grid,
            "solution": self.solution,
            "difficulty": self.difficulty,
            "current_state": self.grid,
        }

        try:
            json_str = json.dumps(data)
            compressed = zlib.compress(json_str.encode())
            encoded = base64.b64encode(compressed).decode()

            # Show export dialog
            self._show_export_dialog(encoded)
        except Exception as e:
            messagebox.showerror("Export Error", f"Failed to export puzzle: {str(e)}")

    def import_puzzle(self):
        """Import puzzle from code"""
        self._show_import_dialog()

    def show_statistics(self):
        """Show game statistics"""
        self._show_statistics_dialog()

    def _add_to_history(self, action):
        """Add action to history for undo/redo"""
        # Remove any actions after current index
        self.history = self.history[: self.history_index + 1]
        self.history.append(action)
        self.history_index += 1

        # Limit history size
        if len(self.history) > self.max_history:
            self.history.pop(0)
            self.history_index -= 1

    def _start_timer(self):
        """Start the game timer"""
        def update_timer():
            if self.timer_running:
                self.elapsed_time = int(time.time() - self.start_time)
                minutes = self.elapsed_time // 60
                seconds = self.elapsed_time % 60
                self.control_panel.update_timer(minutes, seconds)

            self.after(1000, update_timer)

        update_timer()

    def _celebrate_completion(self):
        """Celebrate puzzle completion with animations"""
        sound_manager.play_success()

        # Animate all cells with a wave effect
        sequence = []
        for i in range(9):
            for j in range(9):
                cell = self.board.cells[(i, j)]
                sequence.append((cell, "pulse", theme_manager.get_theme()["correct_light"], 400, 1))

        animation_manager.animate_sequence(sequence, delay=30)

    def _update_completion_stats(self, elapsed_time: int):
        """Update completion statistics"""
        stats = self.stats[self.difficulty]
        stats["games_completed"] += 1
        stats["total_time"] += elapsed_time

        if stats["best_time"] is None or elapsed_time < stats["best_time"]:
            stats["best_time"] = elapsed_time

        self._save_stats()

    def _load_stats(self) -> Dict[str, Any]:
        """Load statistics from file"""
        try:
            if os.path.exists(self.stats_file):
                with open(self.stats_file, "r") as f:
                    stats = json.load(f)
            else:
                stats = {}
        except Exception:
            stats = {}

        # Initialize missing difficulty stats
        for difficulty in ["easy", "medium", "hard", "expert"]:
            if difficulty not in stats:
                stats[difficulty] = {
                    "games_started": 0,
                    "games_completed": 0,
                    "total_time": 0,
                    "best_time": None,
                }

        return stats

    def _save_stats(self):
        """Save statistics to file"""
        try:
            with open(self.stats_file, "w") as f:
                json.dump(self.stats, f, indent=2)
        except Exception as e:
            print(f"Failed to save stats: {e}")

    def _show_export_dialog(self, code: str):
        """Show export dialog"""
        dialog = tk.Toplevel(self)
        dialog.title("Export Puzzle")
        dialog.geometry("500x300")
        dialog.transient(self)
        dialog.grab_set()

        theme = theme_manager.get_theme()
        dialog.configure(bg=theme["bg"]) 

        tk.Label(
            dialog,
            text="Copy this code to share the puzzle:",
            font=("Segoe UI", 12, "bold"),
            bg=theme["bg"],
            fg=theme["text"],
        ).pack(pady=20)

        text_frame = tk.Frame(dialog, bg=theme["bg"]) 
        text_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))

        text_widget = tk.Text(
            text_frame,
            wrap=tk.WORD,
            font=("Consolas", 10),
            bg=theme["surface"],
            fg=theme["text"],
            selectbackground=theme["selected"],
        )
        text_widget.pack(fill=tk.BOTH, expand=True)
        text_widget.insert("1.0", code)
        text_widget.config(state="disabled")

        def copy_to_clipboard():
            self.clipboard_clear()
            self.clipboard_append(code)
            messagebox.showinfo("Copied", "Puzzle code copied to clipboard!")
            dialog.destroy()

        button_frame = tk.Frame(dialog, bg=theme["bg"]) 
        button_frame.pack(pady=10)

        tk.Button(
            button_frame,
            text="Copy to Clipboard",
            command=copy_to_clipboard,
            font=("Segoe UI", 10, "bold"),
            bg=theme["primary"],
            fg=theme["text_on_primary"],
            relief=tk.FLAT,
            padx=20,
            pady=10,
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            button_frame,
            text="Close",
            command=dialog.destroy,
            font=("Segoe UI", 10),
            bg=theme["surface"],
            fg=theme["text"],
            relief=tk.FLAT,
            padx=20,
            pady=10,
        ).pack(side=tk.LEFT, padx=5)

    def _show_import_dialog(self):
        """Show import dialog"""
        dialog = tk.Toplevel(self)
        dialog.title("Import Puzzle")
        dialog.geometry("500x300")
        dialog.transient(self)
        dialog.grab_set()

        theme = theme_manager.get_theme()
        dialog.configure(bg=theme["bg"]) 

        tk.Label(
            dialog,
            text="Paste puzzle code here:",
            font=("Segoe UI", 12, "bold"),
            bg=theme["bg"],
            fg=theme["text"],
        ).pack(pady=20)

        text_frame = tk.Frame(dialog, bg=theme["bg"]) 
        text_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))

        text_widget = tk.Text(
            text_frame,
            wrap=tk.WORD,
            font=("Consolas", 10),
            bg=theme["surface"],
            fg=theme["text"],
            selectbackground=theme["selected"],
        )
        text_widget.pack(fill=tk.BOTH, expand=True)

        def do_import():
            try:
                code = text_widget.get("1.0", "end-1c").strip()
                if not code:
                    messagebox.showerror("Error", "Please enter a puzzle code.")
                    return

                # Decode the puzzle
                compressed = base64.b64decode(code)
                json_str = zlib.decompress(compressed).decode()
                data = json.loads(json_str)

                # Load the puzzle
                self.original_grid = data["grid"]
                self.solution = data["solution"]
                self.difficulty = data.get("difficulty", "medium")

                # Load current state if available
                if "current_state" in data:
                    self.grid = data["current_state"]
                else:
                    self.grid = deepcopy(self.original_grid)

                # Update UI
                self.control_panel.set_difficulty(self.difficulty)
                self.board.load_grid(self.grid, self.original_grid, animate=True)

                # Reset game state
                self.errors = 0
                self.start_time = time.time()
                self.timer_running = True
                self.history = []
                self.history_index = -1
                self.control_panel.update_errors(self.errors, self.max_errors)

                dialog.destroy()
                messagebox.showinfo("Success", "Puzzle imported successfully!")

            except Exception as e:
                messagebox.showerror("Error", f"Failed to import puzzle: {str(e)}")

        button_frame = tk.Frame(dialog, bg=theme["bg"]) 
        button_frame.pack(pady=10)

        tk.Button(
            button_frame,
            text="Import",
            command=do_import,
            font=("Segoe UI", 10, "bold"),
            bg=theme["primary"],
            fg=theme["text_on_primary"],
            relief=tk.FLAT,
            padx=20,
            pady=10,
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            button_frame,
            text="Cancel",
            command=dialog.destroy,
            font=("Segoe UI", 10),
            bg=theme["surface"],
            fg=theme["text"],
            relief=tk.FLAT,
            padx=20,
            pady=10,
        ).pack(side=tk.LEFT, padx=5)

    def _show_statistics_dialog(self):
        """Show statistics dialog"""
        dialog = tk.Toplevel(self)
        dialog.title("Game Statistics")
        dialog.geometry("600x500")
        dialog.transient(self)
        dialog.grab_set()

        theme = theme_manager.get_theme()
        dialog.configure(bg=theme["bg"]) 

        # Title
        tk.Label(
            dialog,
            text="Game Statistics",
            font=("Segoe UI", 16, "bold"),
            bg=theme["bg"],
            fg=theme["text"],
        ).pack(pady=20)

        # Statistics for each difficulty
        for difficulty in ["easy", "medium", "hard", "expert"]:
            frame = tk.LabelFrame(
                dialog,
                text=difficulty.capitalize(),
                font=("Segoe UI", 12, "bold"),
                bg=theme["bg"],
                fg=theme["text"],
                labelanchor=tk.NW,
            )
            frame.pack(fill=tk.X, padx=20, pady=10)

            stats = self.stats[difficulty]
            started = stats["games_started"]
            completed = stats["games_completed"]
            total_time = stats["total_time"]
            best_time = stats["best_time"]

            win_rate = (completed / started * 100) if started > 0 else 0
            avg_time = (total_time / completed) if completed > 0 else 0

            # Create grid for stats
            info_frame = tk.Frame(frame, bg=theme["bg"]) 
            info_frame.pack(fill=tk.X, padx=10, pady=10)

            labels = [
                f"Games Started: {started}",
                f"Games Completed: {completed}",
                f"Win Rate: {win_rate:.1f}%",
                f"Average Time: {int(avg_time//60)}:{int(avg_time%60):02d}",
                f"Best Time: {int(best_time//60) if best_time else 0}:{int(best_time%60) if best_time else 0:02d}",
            ]

            for i, text in enumerate(labels):
                tk.Label(
                    info_frame,
                    text=text,
                    font=("Segoe UI", 10),
                    bg=theme["bg"],
                    fg=theme["text"],
                    anchor=tk.W,
                ).pack(fill=tk.X, pady=2)

        # Buttons
        button_frame = tk.Frame(dialog, bg=theme["bg"]) 
        button_frame.pack(pady=20)

        def reset_stats():
            if messagebox.askyesno(
                "Reset Statistics", "Are you sure you want to reset all statistics?"
            ):
                self.stats = self._load_stats()  # This reinitializes with empty stats
                self._save_stats()
                dialog.destroy()
                messagebox.showinfo("Reset", "Statistics have been reset!")

        tk.Button(
            button_frame,
            text="Reset Statistics",
            command=reset_stats,
            font=("Segoe UI", 10),
            bg=theme["error"],
            fg=theme["text_on_primary"],
            relief=tk.FLAT,
            padx=20,
            pady=10,
        ).pack(side=tk.LEFT, padx=5)

        tk.Button(
            button_frame,
            text="Close",
            command=dialog.destroy,
            font=("Segoe UI", 10),
            bg=theme["primary"],
            fg=theme["text_on_primary"],
            relief=tk.FLAT,
            padx=20,
            pady=10,
        ).pack(side=tk.LEFT, padx=5)

    def _on_theme_changed(self, new_theme):
        """Handle theme change"""
        self.configure(bg=new_theme["bg"]) 

        # Update all child widgets recursively
        def update_widget_theme(widget):
            try:
                if isinstance(widget, tk.Frame):
                    widget.config(bg=new_theme["bg"]) 
                elif isinstance(widget, tk.Label):
                    widget.config(bg=new_theme["bg"], fg=new_theme["text"]) 

                for child in widget.winfo_children():
                    update_widget_theme(child)
            except tk.TclError:
                pass

        for child in self.winfo_children():
            update_widget_theme(child)

    def destroy(self):
        """Clean up when application is destroyed"""
        theme_manager.remove_observer(self._on_theme_changed)
        super().destroy()


if __name__ == "__main__":
    app = EnhancedSudokuGame()
    app.mainloop()

