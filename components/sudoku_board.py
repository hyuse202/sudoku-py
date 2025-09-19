"""
Enhanced Sudoku game board with modern styling and animations.
"""
import tkinter as tk
from typing import Callable, Optional, Tuple, List
from components.sudoku_cell import SudokuCell
from themes.theme_manager import theme_manager
from utils.animations import animation_manager


class SudokuBoard(tk.Frame):
    """Enhanced Sudoku game board with modern styling"""
    
    def __init__(self, parent, on_cell_click: Callable[[int, int], None] = None):
        super().__init__(parent, bg='#000000', relief=tk.FLAT, bd=0)
        
        self.on_cell_click = on_cell_click
        self.cells = {}
        self.selected_cell = None
        
        self._setup_board()
        
        # Subscribe to theme changes
        theme_manager.add_observer(self._on_theme_changed)
    
    def _setup_board(self):
        """Setup the 9x9 Sudoku board with proper spacing and borders"""
        # Configure grid weights for responsive design
        for i in range(9):
            self.grid_rowconfigure(i, weight=1, minsize=50)
            self.grid_columnconfigure(i, weight=1, minsize=50)
        
        # Create cells with appropriate spacing for 3x3 blocks
        for row in range(9):
            for col in range(9):
                # Calculate padding for 3x3 block separation
                padx = self._get_cell_padding_x(col)
                pady = self._get_cell_padding_y(row)
                
                # Create cell
                cell = SudokuCell(
                    self, 
                    row, 
                    col, 
                    on_click_callback=self._on_cell_click
                )
                
                cell.grid(
                    row=row, 
                    column=col, 
                    padx=padx, 
                    pady=pady, 
                    sticky='nsew'
                )
                
                self.cells[(row, col)] = cell
        
        self.update_theme()
    
    def _get_cell_padding_x(self, col: int) -> Tuple[int, int]:
        """Get horizontal padding for cell based on column"""
        left_pad = 3 if col % 3 == 0 and col > 0 else 1
        right_pad = 3 if col == 8 else 1
        return (left_pad, right_pad)
    
    def _get_cell_padding_y(self, row: int) -> Tuple[int, int]:
        """Get vertical padding for cell based on row"""
        top_pad = 3 if row % 3 == 0 and row > 0 else 1
        bottom_pad = 3 if row == 8 else 1
        return (top_pad, bottom_pad)
    
    def _on_cell_click(self, row: int, col: int):
        """Handle cell click"""
        self.select_cell(row, col)
        if self.on_cell_click:
            self.on_cell_click(row, col)
    
    def select_cell(self, row: int, col: int, animate: bool = True):
        """Select a specific cell"""
        # Deselect previous cell
        if self.selected_cell:
            prev_row, prev_col = self.selected_cell
            self.cells[(prev_row, prev_col)].set_selected(False, animate=animate)
        
        # Select new cell
        self.selected_cell = (row, col)
        self.cells[(row, col)].set_selected(True, animate=animate)
        
        # Highlight related cells (same row, column, and 3x3 block)
        self._highlight_related_cells(row, col, animate=animate)
    
    def clear_selection(self, animate: bool = True):
        """Clear cell selection"""
        if self.selected_cell:
            row, col = self.selected_cell
            self.cells[(row, col)].set_selected(False, animate=animate)
            self.selected_cell = None
        self._clear_highlights(animate=animate)
    
    def _highlight_related_cells(self, row: int, col: int, animate: bool = True):
        """Highlight cells in same row, column, and 3x3 block"""
        # This could be implemented to show subtle highlighting
        # For now, we'll keep it simple and just select the clicked cell
        pass
    
    def _clear_highlights(self, animate: bool = True):
        """Clear any highlighted cells"""
        # This would clear any related cell highlights
        pass
    
    def set_cell_value(self, row: int, col: int, value: int, is_given: bool = False, animate: bool = True):
        """Set value of a specific cell"""
        if (row, col) in self.cells:
            self.cells[(row, col)].set_value(value, is_given, animate)
    
    def get_cell_value(self, row: int, col: int) -> int:
        """Get value of a specific cell"""
        if (row, col) in self.cells:
            return self.cells[(row, col)].value
        return 0
    
    def toggle_pencil_mark(self, row: int, col: int, num: int, animate: bool = True):
        """Toggle pencil mark in a cell"""
        if (row, col) in self.cells:
            self.cells[(row, col)].toggle_pencil_mark(num, animate)
    
    def clear_pencil_marks(self, row: int, col: int, animate: bool = True):
        """Clear pencil marks in a cell"""
        if (row, col) in self.cells:
            self.cells[(row, col)].clear_pencil_marks(animate)
    
    def set_cell_error(self, row: int, col: int, error: bool, animate: bool = True):
        """Set error state for a cell"""
        if (row, col) in self.cells:
            self.cells[(row, col)].set_error(error, animate)
    
    def set_cell_hint(self, row: int, col: int, hint: bool, animate: bool = True):
        """Set hint state for a cell"""
        if (row, col) in self.cells:
            self.cells[(row, col)].set_hint(hint, animate)
    
    def set_cell_correct(self, row: int, col: int, correct: bool, animate: bool = True):
        """Set correct state for a cell"""
        if (row, col) in self.cells:
            self.cells[(row, col)].set_correct(correct, animate)
    
    def flash_error_cells(self, cells: List[Tuple[int, int]]):
        """Flash error animation on specific cells"""
        for row, col in cells:
            if (row, col) in self.cells:
                self.cells[(row, col)].flash_error()
    
    def clear_all_states(self, animate: bool = True):
        """Clear error, hint, and correct states from all cells"""
        for cell in self.cells.values():
            cell.set_error(False, animate)
            cell.set_hint(False, animate)
            cell.set_correct(False, animate)
    
    def load_grid(self, grid: List[List[int]], given_grid: List[List[int]] = None, animate: bool = True):
        """Load a complete grid into the board"""
        # Animate cells in sequence for visual appeal
        if animate:
            sequence = []
            for i in range(9):
                for j in range(9):
                    value = grid[i][j]
                    is_given = given_grid[i][j] != 0 if given_grid else value != 0
                    cell = self.cells[(i, j)]
                    
                    # Add to animation sequence
                    sequence.append((cell, 'fade_in', 200))
                    
                    # Set the value
                    cell.set_value(value, is_given, animate=False)
            
            # Animate the sequence
            animation_manager.animate_sequence(sequence, delay=20)
        else:
            # Load without animation
            for i in range(9):
                for j in range(9):
                    value = grid[i][j]
                    is_given = given_grid[i][j] != 0 if given_grid else value != 0
                    self.cells[(i, j)].set_value(value, is_given, animate=False)
    
    def reset_board(self, animate: bool = True):
        """Reset the board to empty state"""
        if animate:
            # Animate clearing in reverse order
            sequence = []
            for i in range(8, -1, -1):
                for j in range(8, -1, -1):
                    cell = self.cells[(i, j)]
                    sequence.append((cell, 'fade_out', 150))
            
            animation_manager.animate_sequence(sequence, delay=10)
            
            # Clear values after animation
            self.after(200, lambda: self._clear_all_values())
        else:
            self._clear_all_values()
    
    def _clear_all_values(self):
        """Clear all cell values"""
        for cell in self.cells.values():
            cell.set_value(0, False, animate=False)
            cell.clear_pencil_marks(animate=False)
            cell.set_selected(False, animate=False)
            cell.set_error(False, animate=False)
            cell.set_hint(False, animate=False)
            cell.set_correct(False, animate=False)
        self.selected_cell = None
    
    def update_theme(self):
        """Update board theme"""
        theme = theme_manager.get_theme()
        self.config(bg=theme['border_thick'])
        
        # Update all cells
        for cell in self.cells.values():
            cell.update_appearance(animate=True)
    
    def _on_theme_changed(self, new_theme):
        """Handle theme change"""
        self.update_theme()
    
    def get_selected_cell(self) -> Optional[Tuple[int, int]]:
        """Get currently selected cell coordinates"""
        return self.selected_cell
    
    def is_cell_given(self, row: int, col: int) -> bool:
        """Check if cell is a given (non-editable) cell"""
        if (row, col) in self.cells:
            return self.cells[(row, col)].is_given
        return False
    
    def get_grid_state(self) -> List[List[int]]:
        """Get current state of the grid"""
        grid = [[0]*9 for _ in range(9)]
        for i in range(9):
            for j in range(9):
                grid[i][j] = self.get_cell_value(i, j)
        return grid
    
    def destroy(self):
        """Clean up when board is destroyed"""
        theme_manager.remove_observer(self._on_theme_changed)
        super().destroy()