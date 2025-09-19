"""
Enhanced Sudoku cell component with animations and improved styling.
"""
import tkinter as tk
from tkinter import font
from typing import Set, Optional, Callable
from utils.animations import animation_manager
from themes.theme_manager import theme_manager
from utils.sound_manager import sound_manager


class SudokuCell(tk.Frame):
    """Enhanced Sudoku cell with animations and modern styling"""
    
    def __init__(self, parent, row: int, col: int, on_click_callback: Callable = None):
        super().__init__(parent, relief=tk.FLAT, bd=0, highlightthickness=2)
        
        self.row = row
        self.col = col
        self.on_click_callback = on_click_callback
        
        # Cell state
        self.value = 0
        self.is_given = False
        self.is_selected = False
        self.is_error = False
        self.is_hint = False
        self.is_correct = False
        self.pencil_marks: Set[int] = set()
        
        # Animation state
        self.animator = animation_manager.get_animator(self)
        self.is_animating = False
        
        # Create UI elements
        self._setup_ui()
        self._bind_events()
        self.update_appearance()
        
        # Subscribe to theme changes
        theme_manager.add_observer(self._on_theme_changed)
    
    def _setup_ui(self):
        """Setup the cell UI elements"""
        # Make cell expand to fill space
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        
        # Main container for layered content (use valid background color)
        self.content_frame = tk.Frame(self)
        self.content_frame.grid(row=0, column=0, sticky='nsew', padx=1, pady=1)
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)
        
        # Main value label (large number)
        self.value_label = tk.Label(
            self.content_frame,
            text="",
            font=("Segoe UI", 18, "bold"),
            justify=tk.CENTER,
            relief=tk.FLAT,
            bd=0
        )
        self.value_label.grid(row=0, column=0, sticky='nsew')
        
        # Pencil marks container (3x3 grid of small numbers)
        self.pencil_frame = tk.Frame(self.content_frame, bd=0, relief=tk.FLAT)
        self.pencil_labels = {}
        
        for i in range(1, 10):
            row_pos, col_pos = divmod(i - 1, 3)
            label = tk.Label(
                self.pencil_frame,
                text="",
                font=("Segoe UI", 7),
                justify=tk.CENTER,
                width=1,
                height=1,
                bd=0,
                relief=tk.FLAT
            )
            label.grid(row=row_pos, column=col_pos, sticky='nsew')
            self.pencil_labels[i] = label
        
        # Configure pencil frame grid
        for i in range(3):
            self.pencil_frame.grid_rowconfigure(i, weight=1)
            self.pencil_frame.grid_columnconfigure(i, weight=1)
    
    def _bind_events(self):
        """Bind mouse events"""
        widgets_to_bind = [self, self.content_frame, self.value_label, self.pencil_frame]
        widgets_to_bind.extend(self.pencil_labels.values())
        
        for widget in widgets_to_bind:
            widget.bind("<Button-1>", self._on_click)
            widget.bind("<Enter>", self._on_enter)
            widget.bind("<Leave>", self._on_leave)
    
    def _on_click(self, event):
        """Handle cell click with sound and animation"""
        if not self.is_animating:
            sound_manager.play_click()
            self._animate_click()
            
            if self.on_click_callback:
                self.on_click_callback(self.row, self.col)
    
    def _on_enter(self, event):
        """Handle mouse enter for hover effect"""
        if not self.is_selected and not self.is_animating:
            theme = theme_manager.get_theme()
            self.animator.animate_color(
                self.cget('bg'), 
                theme['hover'], 
                duration=150
            )
    
    def _on_leave(self, event):
        """Handle mouse leave"""
        if not self.is_selected and not self.is_animating:
            self.update_appearance(animate=True)
    
    def _animate_click(self):
        """Animate cell click"""
        self.is_animating = True
        self.animator.animate_scale(1.0, 1.1, duration=100, 
                                  callback=lambda: self.animator.animate_scale(1.1, 1.0, duration=100,
                                                                              callback=self._end_animation))
    
    def _end_animation(self):
        """End animation state"""
        self.is_animating = False
    
    def set_value(self, value: int, is_given: bool = False, animate: bool = True):
        """Set cell value with optional animation"""
        old_value = self.value
        self.value = value
        self.is_given = is_given
        
        if value == 0:
            self.value_label.config(text="")
            if self.pencil_marks:
                self._show_pencil_marks()
            else:
                self._hide_pencil_marks()
        else:
            self.value_label.config(text=str(value))
            self._hide_pencil_marks()
            self.clear_pencil_marks()
            
            # Play sound for number input
            if not is_given and old_value != value:
                sound_manager.play_number_input()
        
        if animate and old_value != value:
            self._animate_value_change()
        
        self.update_appearance(animate=animate)
    
    def _animate_value_change(self):
        """Animate value change"""
        if self.value != 0:
            self.value_label.config(font=("Segoe UI", 14, "bold"))
            self.animator.animate_scale(0.8, 1.0, duration=200)
    
    def toggle_pencil_mark(self, num: int, animate: bool = True):
        """Toggle pencil mark with animation"""
        if self.value != 0:
            return
        
        if num in self.pencil_marks:
            self.pencil_marks.remove(num)
            self.pencil_labels[num].config(text="")
        else:
            self.pencil_marks.add(num)
            self.pencil_labels[num].config(text=str(num))
            if animate:
                pencil_animator = animation_manager.get_animator(self.pencil_labels[num])
                pencil_animator.animate_scale(0.5, 1.0, duration=150)
        
        if animate:
            sound_manager.play_pencil_mark()
        
        self._show_pencil_marks()
    
    def clear_pencil_marks(self, animate: bool = True):
        """Clear all pencil marks"""
        if self.pencil_marks:
            self.pencil_marks.clear()
            for label in self.pencil_labels.values():
                label.config(text="")
            
            if animate:
                sound_manager.play_clear()
    
    def _show_pencil_marks(self):
        """Show pencil marks grid"""
        self.value_label.grid_remove()
        self.pencil_frame.grid(row=0, column=0, sticky='nsew')
    
    def _hide_pencil_marks(self):
        """Hide pencil marks grid"""
        self.pencil_frame.grid_remove()
        self.value_label.grid(row=0, column=0, sticky='nsew')
    
    def set_selected(self, selected: bool, animate: bool = True):
        """Set selection state"""
        if self.is_selected != selected:
            self.is_selected = selected
            self.update_appearance(animate=animate)
    
    def set_error(self, error: bool, animate: bool = True):
        """Set error state with shake animation"""
        if self.is_error != error:
            self.is_error = error
            if error and animate:
                sound_manager.play_error()
                self.animator.shake(intensity=3, duration=300)
            self.update_appearance(animate=animate)
    
    def set_hint(self, hint: bool, animate: bool = True):
        """Set hint state with pulse animation"""
        if self.is_hint != hint:
            self.is_hint = hint
            if hint and animate:
                sound_manager.play_hint()
                theme = theme_manager.get_theme()
                self.animator.pulse(theme['hint_light'], duration=800, cycles=2)
            self.update_appearance(animate=animate)
    
    def set_correct(self, correct: bool, animate: bool = True):
        """Set correct state with celebration animation"""
        if self.is_correct != correct:
            self.is_correct = correct
            if correct and animate:
                theme = theme_manager.get_theme()
                self.animator.animate_color(
                    self.cget('bg'),
                    theme['correct_light'],
                    duration=300,
                    callback=lambda: self.animator.animate_color(
                        theme['correct_light'],
                        self._get_normal_bg_color(),
                        duration=300
                    )
                )
            self.update_appearance(animate=animate)
    
    def flash_error(self):
        """Flash error color briefly"""
        theme = theme_manager.get_theme()
        original_bg = self.cget('bg')
        self.animator.animate_color(original_bg, theme['error_light'], duration=150,
                                  callback=lambda: self.animator.animate_color(
                                      theme['error_light'], original_bg, duration=150))
    
    def update_appearance(self, animate: bool = False):
        """Update visual appearance based on current state"""
        colors = theme_manager.get_cell_colors(
            self.row, self.col,
            is_given=self.is_given,
            is_selected=self.is_selected,
            is_error=self.is_error,
            is_hint=self.is_hint,
            is_correct=self.is_correct
        )
        
        # Update colors
        if animate and not self.is_animating:
            self.animator.animate_color(self.cget('bg'), colors['bg'], duration=200)
        else:
            self.config(bg=colors['bg'])
        
        self.config(highlightcolor=colors['border'])
        self.content_frame.config(bg=colors['bg'])
        self.value_label.config(bg=colors['bg'], fg=colors['fg'])
        self.pencil_frame.config(bg=colors['bg'])
        
        # Update pencil mark colors
        theme = theme_manager.get_theme()
        for label in self.pencil_labels.values():
            label.config(bg=colors['bg'], fg=theme['pencil'])
        
        # Update font weight for given numbers
        if self.is_given:
            self.value_label.config(font=("Segoe UI", 18, "bold"))
        else:
            self.value_label.config(font=("Segoe UI", 18, "normal"))
        
        # Update border highlight
        if self.is_selected:
            self.config(highlightbackground=colors['border'], highlightthickness=3)
        else:
            self.config(highlightbackground=colors['border'], highlightthickness=1)
    
    def _get_normal_bg_color(self) -> str:
        """Get the normal background color for this cell"""
        colors = theme_manager.get_cell_colors(self.row, self.col, is_given=self.is_given)
        return colors['bg']
    
    def _on_theme_changed(self, new_theme):
        """Handle theme change"""
        self.update_appearance(animate=True)
    
    def destroy(self):
        """Clean up when cell is destroyed"""
        theme_manager.remove_observer(self._on_theme_changed)
        animation_manager.cleanup(self)
        super().destroy()