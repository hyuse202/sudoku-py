"""
Theme definitions for the Sudoku game with improved color schemes and styling.
"""
from typing import Dict, Any


class ThemeManager:
    """Manages application themes with enhanced visual design"""
    
    THEMES = {
        "light": {
            "name": "Light",
            "bg": "#f8f9fa",
            "surface": "#ffffff",
            "surface_variant": "#f1f3f4",
            "cell": "#ffffff",
            "cell_alt": "#f8f9fa",
            "given": "#e8eaed",
            "selected": "#4285f4",
            "selected_light": "#e3f2fd",
            "error": "#ea4335",
            "error_light": "#ffebee",
            "hint": "#34a853",
            "hint_light": "#e8f5e8",
            "correct": "#34a853",
            "correct_light": "#e8f5e8",
            "text": "#202124",
            "text_secondary": "#5f6368",
            "text_on_primary": "#ffffff",
            "pencil": "#9aa0a6",
            "border": "#dadce0",
            "border_thick": "#5f6368",
            "primary": "#4285f4",
            "primary_dark": "#1a73e8",
            "secondary": "#34a853",
            "accent": "#ff6d01",
            "shadow": "rgba(0,0,0,0.1)",
            "focus": "#4285f4",
            "hover": "#f1f3f4"
        },
        "dark": {
            "name": "Dark",
            "bg": "#121212",
            "surface": "#1e1e1e",
            "surface_variant": "#2d2d2d",
            "cell": "#1e1e1e",
            "cell_alt": "#2d2d2d",
            "given": "#3c4043",
            "selected": "#1976d2",
            "selected_light": "#0d47a1",
            "error": "#cf6679",
            "error_light": "#3d1a1a",
            "hint": "#4caf50",
            "hint_light": "#1b3b1e",
            "correct": "#4caf50",
            "correct_light": "#1b3b1e",
            "text": "#e8eaed",
            "text_secondary": "#9aa0a6",
            "text_on_primary": "#ffffff",
            "pencil": "#80868b",
            "border": "#3c4043",
            "border_thick": "#5f6368",
            "primary": "#1976d2",
            "primary_dark": "#0d47a1",
            "secondary": "#4caf50",
            "accent": "#ff8a65",
            "shadow": "rgba(0,0,0,0.3)",
            "focus": "#1976d2",
            "hover": "#3c4043"
        },
        "blue": {
            "name": "Ocean Blue",
            "bg": "#e3f2fd",
            "surface": "#ffffff",
            "surface_variant": "#f5f5f5",
            "cell": "#ffffff",
            "cell_alt": "#f8fbff",
            "given": "#e1f5fe",
            "selected": "#2196f3",
            "selected_light": "#bbdefb",
            "error": "#f44336",
            "error_light": "#ffebee",
            "hint": "#4caf50",
            "hint_light": "#e8f5e8",
            "correct": "#4caf50",
            "correct_light": "#e8f5e8",
            "text": "#0d47a1",
            "text_secondary": "#1565c0",
            "text_on_primary": "#ffffff",
            "pencil": "#64b5f6",
            "border": "#90caf9",
            "border_thick": "#1976d2",
            "primary": "#2196f3",
            "primary_dark": "#1976d2",
            "secondary": "#03dac6",
            "accent": "#ff5722",
            "shadow": "rgba(33,150,243,0.2)",
            "focus": "#2196f3",
            "hover": "#e3f2fd"
        },
        "warm": {
            "name": "Warm Autumn",
            "bg": "#fff8e1",
            "surface": "#ffffff",
            "surface_variant": "#fafafa",
            "cell": "#ffffff",
            "cell_alt": "#fffbf0",
            "given": "#fff3e0",
            "selected": "#ff8f00",
            "selected_light": "#ffe0b2",
            "error": "#d32f2f",
            "error_light": "#ffebee",
            "hint": "#388e3c",
            "hint_light": "#e8f5e8",
            "correct": "#388e3c",
            "correct_light": "#e8f5e8",
            "text": "#e65100",
            "text_secondary": "#ff8f00",
            "text_on_primary": "#ffffff",
            "pencil": "#ffb74d",
            "border": "#ffcc02",
            "border_thick": "#f57c00",
            "primary": "#ff8f00",
            "primary_dark": "#f57c00",
            "secondary": "#4caf50",
            "accent": "#e91e63",
            "shadow": "rgba(255,143,0,0.2)",
            "focus": "#ff8f00",
            "hover": "#fff8e1"
        },
        "mint": {
            "name": "Mint Fresh",
            "bg": "#e8f5e8",
            "surface": "#ffffff",
            "surface_variant": "#f5f5f5",
            "cell": "#ffffff",
            "cell_alt": "#f0fff0",
            "given": "#e0f2e0",
            "selected": "#4caf50",
            "selected_light": "#c8e6c9",
            "error": "#e53935",
            "error_light": "#ffebee",
            "hint": "#2196f3",
            "hint_light": "#e3f2fd",
            "correct": "#388e3c",
            "correct_light": "#e8f5e8",
            "text": "#1b5e20",
            "text_secondary": "#388e3c",
            "text_on_primary": "#ffffff",
            "pencil": "#81c784",
            "border": "#a5d6a7",
            "border_thick": "#388e3c",
            "primary": "#4caf50",
            "primary_dark": "#388e3c",
            "secondary": "#2196f3",
            "accent": "#ff5722",
            "shadow": "rgba(76,175,80,0.2)",
            "focus": "#4caf50",
            "hover": "#e8f5e8"
        },
        "purple": {
            "name": "Royal Purple",
            "bg": "#f3e5f5",
            "surface": "#ffffff",
            "surface_variant": "#fafafa",
            "cell": "#ffffff",
            "cell_alt": "#f8f5f8",
            "given": "#ede7f6",
            "selected": "#9c27b0",
            "selected_light": "#e1bee7",
            "error": "#d32f2f",
            "error_light": "#ffebee",
            "hint": "#4caf50",
            "hint_light": "#e8f5e8",
            "correct": "#4caf50",
            "correct_light": "#e8f5e8",
            "text": "#4a148c",
            "text_secondary": "#7b1fa2",
            "text_on_primary": "#ffffff",
            "pencil": "#ba68c8",
            "border": "#ce93d8",
            "border_thick": "#7b1fa2",
            "primary": "#9c27b0",
            "primary_dark": "#7b1fa2",
            "secondary": "#00bcd4",
            "accent": "#ff5722",
            "shadow": "rgba(156,39,176,0.2)",
            "focus": "#9c27b0",
            "hover": "#f3e5f5"
        }
    }
    
    def __init__(self, initial_theme: str = "light"):
        self.current_theme = initial_theme
        self._observers = []
    
    def get_theme(self, theme_name: str = None) -> Dict[str, Any]:
        """Get theme by name or current theme"""
        if theme_name is None:
            theme_name = self.current_theme
        return self.THEMES.get(theme_name, self.THEMES["light"])
    
    def set_theme(self, theme_name: str):
        """Set current theme and notify observers"""
        if theme_name in self.THEMES:
            self.current_theme = theme_name
            self._notify_observers()
    
    def get_available_themes(self) -> list:
        """Get list of available theme names"""
        return list(self.THEMES.keys())
    
    def get_theme_display_names(self) -> Dict[str, str]:
        """Get mapping of theme keys to display names"""
        return {key: theme["name"] for key, theme in self.THEMES.items()}
    
    def add_observer(self, callback):
        """Add theme change observer"""
        self._observers.append(callback)
    
    def remove_observer(self, callback):
        """Remove theme change observer"""
        if callback in self._observers:
            self._observers.remove(callback)
    
    def _notify_observers(self):
        """Notify all observers of theme change"""
        for callback in self._observers:
            try:
                callback(self.get_theme())
            except Exception as e:
                print(f"Error notifying theme observer: {e}")
    
    def get_cell_colors(self, row: int, col: int, is_given: bool = False, 
                       is_selected: bool = False, is_error: bool = False, 
                       is_hint: bool = False, is_correct: bool = False) -> Dict[str, str]:
        """Get appropriate colors for a cell based on its state"""
        theme = self.get_theme()
        
        # Priority order: error > hint > correct > selected > given > normal
        if is_error:
            return {
                "bg": theme["error_light"],
                "fg": theme["text"],
                "border": theme["error"]
            }
        elif is_hint:
            return {
                "bg": theme["hint_light"],
                "fg": theme["text"],
                "border": theme["hint"]
            }
        elif is_correct:
            return {
                "bg": theme["correct_light"],
                "fg": theme["text"],
                "border": theme["correct"]
            }
        elif is_selected:
            return {
                "bg": theme["selected_light"],
                "fg": theme["text"],
                "border": theme["selected"]
            }
        elif is_given:
            return {
                "bg": theme["given"],
                "fg": theme["text"],
                "border": theme["border"]
            }
        else:
            # Checkerboard pattern for 3x3 blocks
            block = (row // 3) * 3 + (col // 3)
            bg = theme["cell_alt"] if block % 2 == 0 else theme["cell"]
            return {
                "bg": bg,
                "fg": theme["text"],
                "border": theme["border"]
            }
    
    def get_button_style(self, variant: str = "primary") -> Dict[str, str]:
        """Get button styling for different variants"""
        theme = self.get_theme()
        
        styles = {
            "primary": {
                "bg": theme["primary"],
                "fg": theme["text_on_primary"],
                "active_bg": theme["primary_dark"],
                "hover_bg": theme["primary_dark"],
                "border": theme["primary"]
            },
            "secondary": {
                "bg": theme["secondary"],
                "fg": theme["text_on_primary"],
                "active_bg": theme["secondary"],
                "hover_bg": theme["secondary"],
                "border": theme["secondary"]
            },
            "outline": {
                "bg": theme["surface"],
                "fg": theme["primary"],
                "active_bg": theme["selected_light"],
                "hover_bg": theme["hover"],
                "border": theme["primary"]
            },
            "ghost": {
                "bg": theme["bg"],
                "fg": theme["text_secondary"],
                "active_bg": theme["hover"],
                "hover_bg": theme["hover"],
                "border": theme["bg"]
            }
        }
        
        return styles.get(variant, styles["primary"])


# Global theme manager instance
theme_manager = ThemeManager()