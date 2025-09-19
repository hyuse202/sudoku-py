"""
Sudoku game engine for generating and solving puzzles.
"""
import random
from copy import deepcopy
from typing import List, Tuple, Optional


class SudokuEngine:
    """Generate and solve Sudoku puzzles"""
    
    @staticmethod
    def generate_complete_grid() -> List[List[int]]:
        """Generate a complete valid Sudoku grid"""
        grid = [[0]*9 for _ in range(9)]
        
        # Fill diagonal 3x3 boxes first
        for box in range(0, 9, 3):
            nums = list(range(1, 10))
            random.shuffle(nums)
            for i in range(3):
                for j in range(3):
                    grid[box+i][box+j] = nums[i*3+j]
        
        # Solve the rest
        SudokuEngine.solve_grid(grid)
        return grid
    
    @staticmethod
    def solve_grid(grid: List[List[int]]) -> bool:
        """Solve Sudoku using backtracking"""
        empty = SudokuEngine.find_empty(grid)
        if not empty:
            return True
        
        row, col = empty
        for num in range(1, 10):
            if SudokuEngine.is_valid(grid, num, row, col):
                grid[row][col] = num
                if SudokuEngine.solve_grid(grid):
                    return True
                grid[row][col] = 0
        return False
    
    @staticmethod
    def find_empty(grid: List[List[int]]) -> Optional[Tuple[int, int]]:
        """Find empty cell"""
        for i in range(9):
            for j in range(9):
                if grid[i][j] == 0:
                    return (i, j)
        return None
    
    @staticmethod
    def is_valid(grid: List[List[int]], num: int, row: int, col: int) -> bool:
        """Check if number is valid at position"""
        # Check row
        for j in range(9):
            if grid[row][j] == num and j != col:
                return False
        
        # Check column
        for i in range(9):
            if grid[i][col] == num and i != row:
                return False
        
        # Check 3x3 box
        box_row, box_col = 3 * (row // 3), 3 * (col // 3)
        for i in range(box_row, box_row + 3):
            for j in range(box_col, box_col + 3):
                if grid[i][j] == num and (i, j) != (row, col):
                    return False
        
        return True
    
    @staticmethod
    def create_puzzle(difficulty: str = "medium") -> Tuple[List[List[int]], List[List[int]]]:
        """Create puzzle by removing numbers from complete grid"""
        grid = SudokuEngine.generate_complete_grid()
        solution = deepcopy(grid)
        
        # Determine cells to remove based on difficulty
        cells_to_remove = {
            "easy": 35, 
            "medium": 45, 
            "hard": 55,
            "expert": 65
        }[difficulty]
        
        cells = [(i, j) for i in range(9) for j in range(9)]
        random.shuffle(cells)
        
        for _ in range(cells_to_remove):
            if cells:
                row, col = cells.pop()
                grid[row][col] = 0
        
        return grid, solution
    
    @staticmethod
    def count_solutions(grid: List[List[int]]) -> int:
        """Count number of possible solutions (for puzzle validation)"""
        empty = SudokuEngine.find_empty(grid)
        if not empty:
            return 1
        
        row, col = empty
        count = 0
        for num in range(1, 10):
            if SudokuEngine.is_valid(grid, num, row, col):
                grid[row][col] = num
                count += SudokuEngine.count_solutions(grid)
                grid[row][col] = 0
                if count > 1:  # Early termination if multiple solutions found
                    break
        return count
    
    @staticmethod
    def get_hint(grid: List[List[int]], solution: List[List[int]]) -> Optional[Tuple[int, int, int]]:
        """Get a hint for the current grid state"""
        empty_cells = [(i, j) for i in range(9) for j in range(9) 
                      if grid[i][j] == 0]
        
        if empty_cells:
            row, col = random.choice(empty_cells)
            value = solution[row][col]
            return (row, col, value)
        return None
    
    @staticmethod
    def is_completed(grid: List[List[int]]) -> bool:
        """Check if puzzle is completely filled"""
        return all(grid[i][j] != 0 for i in range(9) for j in range(9))
    
    @staticmethod
    def is_solved_correctly(grid: List[List[int]], solution: List[List[int]]) -> bool:
        """Check if puzzle is solved correctly"""
        return grid == solution