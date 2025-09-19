"""
Enhanced control panel with modern buttons and improved layout.
"""
import tkinter as tk
from tkinter import ttk
from typing import Callable, Dict
from themes.theme_manager import theme_manager
from utils.sound_manager import sound_manager
from utils.animations import animation_manager


class ModernButton(tk.Button):
    """Modern styled button with hover effects and animations"""

    def __init__(self, parent, text: str = "", command: Callable = None,
                 variant: str = "primary", width: int = 15, **kwargs):

        self.variant = variant
        self.animator = None

        # Get theme-appropriate styling
        style = theme_manager.get_button_style(variant)

        super().__init__(
            parent,
            text=text,
            command=self._on_click,
            font=("Segoe UI", 10, "normal"),
            relief=tk.FLAT,
            bd=0,
            width=width,
            height=2,
            cursor="hand2",
            bg=style["bg"],
            fg=style["fg"],
            activebackground=style["active_bg"],
            **kwargs
        )

        self.original_command = command
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)

        # Initialize animator
        self.animator = animation_manager.get_animator(self)

        # Subscribe to theme changes
        theme_manager.add_observer(self._on_theme_changed)

    def _on_click(self):
        """Handle button click with sound and animation"""
        sound_manager.play_button_click()
        self._animate_click()

        if self.original_command:
            self.original_command()

    def _on_enter(self, event):
        """Handle mouse enter"""
        style = theme_manager.get_button_style(self.variant)
        self.animator.animate_color(self.cget('bg'), style["hover_bg"], duration=150)

    def _on_leave(self, event):
        """Handle mouse leave"""
        style = theme_manager.get_button_style(self.variant)
        self.animator.animate_color(self.cget('bg'), style["bg"], duration=150)

    def _animate_click(self):
        """Animate button click"""
        self.animator.animate_scale(
            1.0, 0.95, duration=50,
            callback=lambda: self.animator.animate_scale(0.95, 1.0, duration=50)
        )

    def _on_theme_changed(self, new_theme):
        """Handle theme change"""
        style = theme_manager.get_button_style(self.variant)
        self.config(
            bg=style["bg"],
            fg=style["fg"],
            activebackground=style["active_bg"]
        )

    def destroy(self):
        """Clean up when button is destroyed"""
        theme_manager.remove_observer(self._on_theme_changed)
        super().destroy()


class StatsDisplay(tk.Frame):
    """Enhanced statistics display with better formatting"""

    def __init__(self, parent):
        super().__init__(parent, relief=tk.FLAT, bd=0)

        self._setup_ui()
        theme_manager.add_observer(self._on_theme_changed)

    def _setup_ui(self):
        """Setup the statistics display"""
        theme = theme_manager.get_theme()
        self.config(bg=theme["bg"])

        # Timer display
        self.timer_frame = tk.Frame(self, bg=theme["surface"], relief=tk.FLAT, bd=1)
        self.timer_frame.pack(fill=tk.X, pady=(0, 10), padx=5)

        timer_label = tk.Label(
            self.timer_frame,
            text="Time",
            font=("Segoe UI", 9, "normal"),
            bg=theme["surface"],
            fg=theme["text_secondary"]
        )
        timer_label.pack(pady=(5, 0))

        self.timer_value = tk.Label(
            self.timer_frame,
            text="00:00",
            font=("Segoe UI", 16, "bold"),
            bg=theme["surface"],
            fg=theme["text"]
        )
        self.timer_value.pack(pady=(0, 5))

        # Error counter
        self.error_frame = tk.Frame(self, bg=theme["surface"], relief=tk.FLAT, bd=1)
        self.error_frame.pack(fill=tk.X, pady=(0, 10), padx=5)

        error_label = tk.Label(
            self.error_frame,
            text="Errors",
            font=("Segoe UI", 9, "normal"),
            bg=theme["surface"],
            fg=theme["text_secondary"]
        )
        error_label.pack(pady=(5, 0))

        self.error_value = tk.Label(
            self.error_frame,
            text="0 / 3",
            font=("Segoe UI", 14, "bold"),
            bg=theme["surface"],
            fg=theme["text"]
        )
        self.error_value.pack(pady=(0, 5))

        # Difficulty display
        self.diff_frame = tk.Frame(self, bg=theme["surface"], relief=tk.FLAT, bd=1)
        self.diff_frame.pack(fill=tk.X, pady=(0, 10), padx=5)

        diff_label = tk.Label(
            self.diff_frame,
            text="Difficulty",
            font=("Segoe UI", 9, "normal"),
            bg=theme["surface"],
            fg=theme["text_secondary"]
        )
        diff_label.pack(pady=(5, 0))

        self.diff_value = tk.Label(
            self.diff_frame,
            text="Medium",
            font=("Segoe UI", 12, "bold"),
            bg=theme["surface"],
            fg=theme["text"]
        )
        self.diff_value.pack(pady=(0, 5))

    def update_timer(self, minutes: int, seconds: int):
        """Update timer display"""
        self.timer_value.config(text=f"{minutes:02d}:{seconds:02d}")

    def update_errors(self, errors: int, max_errors: int):
        """Update error counter"""
        self.error_value.config(text=f"{errors} / {max_errors}")

        # Change color if near limit
        theme = theme_manager.get_theme()
        if errors >= max_errors - 1:
            self.error_value.config(fg=theme["error"])
        else:
            self.error_value.config(fg=theme["text"])

    def update_difficulty(self, difficulty: str):
        """Update difficulty display"""
        self.diff_value.config(text=difficulty.capitalize())

    def _on_theme_changed(self, new_theme):
        """Handle theme change"""
        self.config(bg=new_theme["bg"])

        # Update all child widgets
        for frame in [self.timer_frame, self.error_frame, self.diff_frame]:
            frame.config(bg=new_theme["surface"])
            for child in frame.winfo_children():
                if isinstance(child, tk.Label):
                    child.config(bg=new_theme["surface"])
                    try:
                        # Best-effort: secondary for small/label text, normal for values
                        font_info = child.cget("font")
                        if isinstance(font_info, tuple) and len(font_info) >= 2 and font_info[1] < 12:
                            child.config(fg=new_theme["text_secondary"])
                        elif isinstance(font_info, str) and " 9 " in f" {font_info} ":
                            child.config(fg=new_theme["text_secondary"])
                        else:
                            child.config(fg=new_theme["text"])
                    except Exception:
                        child.config(fg=new_theme["text"])


class ControlPanel(tk.Frame):
    """Enhanced control panel with modern styling and improved layout"""

    def __init__(self, parent, callbacks: Dict[str, Callable] = None):
        super().__init__(parent, relief=tk.FLAT, bd=0)

        self.callbacks = callbacks or {}

        self._setup_ui()
        theme_manager.add_observer(self._on_theme_changed)

    def _setup_ui(self):
        """Setup the control panel UI"""
        theme = theme_manager.get_theme()
        self.config(bg=theme["bg"])

        # Improve ttk Combobox appearance to match theme
        style = ttk.Style()
        try:
            style.configure(
                "Themed.TCombobox",
                fieldbackground=theme.get("surface", theme.get("bg", "white")),
                background=theme.get("surface", theme.get("bg", "white")),
                foreground=theme.get("text", "black"),
                arrowcolor=theme.get("text", "black"),
                relief=tk.FLAT,
            )
            style.map(
                "Themed.TCombobox",
                fieldbackground=[("readonly", theme.get("surface", theme.get("bg", "white")))],
                foreground=[("!disabled", theme.get("text", "black"))],
                background=[("active", theme.get("surface", theme.get("bg", "white")))],
            )
        except tk.TclError:
            pass

        # Statistics section
        stats_label = tk.Label(
            self,
            text="Game Stats",
            font=("Segoe UI", 12, "bold"),
            bg=theme["bg"],
            fg=theme["text"]
        )
        stats_label.pack(pady=(10, 5))

        self.stats_display = StatsDisplay(self)
        self.stats_display.pack(fill=tk.X, padx=10)

        # Difficulty selector
        diff_label = tk.Label(
            self,
            text="Difficulty",
            font=("Segoe UI", 11, "bold"),
            bg=theme["bg"],
            fg=theme["text"]
        )
        diff_label.pack(pady=(20, 5))

        self.difficulty_var = tk.StringVar(value="medium")
        self.difficulty_combo = ttk.Combobox(
            self,
            textvariable=self.difficulty_var,
            values=["easy", "medium", "hard", "expert"],
            state="readonly",
            width=12,
            font=("Segoe UI", 10),
            style="Themed.TCombobox",
        )
        self.difficulty_combo.pack(pady=(0, 10))
        self.difficulty_combo.bind("<<ComboboxSelected>>", self._on_difficulty_changed)

        # Game control buttons
        controls_label = tk.Label(
            self,
            text="Game Controls",
            font=("Segoe UI", 11, "bold"),
            bg=theme["bg"],
            fg=theme["text"]
        )
        controls_label.pack(pady=(10, 5))

        # Primary action buttons
        primary_frame = tk.Frame(self, bg=theme["bg"])
        primary_frame.pack(fill=tk.X, padx=10, pady=5)

        ModernButton(
            primary_frame,
            text="New Game",
            command=self._call_callback("new_game"),
            variant="primary"
        ).pack(fill=tk.X, pady=2)

        ModernButton(
            primary_frame,
            text="Check Solution",
            command=self._call_callback("check"),
            variant="secondary"
        ).pack(fill=tk.X, pady=2)

        # Game actions
        actions_frame = tk.Frame(self, bg=theme["bg"])
        actions_frame.pack(fill=tk.X, padx=10, pady=5)

        ModernButton(
            actions_frame,
            text="Get Hint",
            command=self._call_callback("hint"),
            variant="outline"
        ).pack(fill=tk.X, pady=2)

        ModernButton(
            actions_frame,
            text="Auto Solve",
            command=self._call_callback("solve"),
            variant="outline"
        ).pack(fill=tk.X, pady=2)

        ModernButton(
            actions_frame,
            text="Reset Puzzle",
            command=self._call_callback("reset"),
            variant="outline"
        ).pack(fill=tk.X, pady=2)

        # Editing controls
        edit_label = tk.Label(
            self,
            text="Edit Controls",
            font=("Segoe UI", 11, "bold"),
            bg=theme["bg"],
            fg=theme["text"]
        )
        edit_label.pack(pady=(15, 5))

        edit_frame = tk.Frame(self, bg=theme["bg"])
        edit_frame.pack(fill=tk.X, padx=10, pady=5)

        ModernButton(
            edit_frame,
            text="Undo",
            command=self._call_callback("undo"),
            variant="ghost",
            width=7
        ).pack(side=tk.LEFT, padx=(0, 5), fill=tk.X, expand=True)

        ModernButton(
            edit_frame,
            text="Redo",
            command=self._call_callback("redo"),
            variant="ghost",
            width=7
        ).pack(side=tk.LEFT, padx=(5, 0), fill=tk.X, expand=True)

        # Mode toggle
        self.pencil_var = tk.BooleanVar()
        self.pencil_check = tk.Checkbutton(
            self,
            text="Pencil Mode",
            variable=self.pencil_var,
            command=self._call_callback("toggle_pencil"),
            font=("Segoe UI", 10),
            bg=theme["bg"],
            fg=theme["text"],
            selectcolor=theme["surface"],
            activebackground=theme["bg"],
            activeforeground=theme["text"]
        )
        self.pencil_check.pack(pady=(10, 5))

        # Theme selector
        theme_label = tk.Label(
            self,
            text="Theme",
            font=("Segoe UI", 11, "bold"),
            bg=theme["bg"],
            fg=theme["text"]
        )
        theme_label.pack(pady=(15, 5))

        theme_names = theme_manager.get_theme_display_names()
        current_theme_key = getattr(theme_manager, "current_theme", None)
        current_theme_display = theme_names.get(
            current_theme_key,
            next(iter(theme_names.values())) if theme_names else ""
        )
        self.theme_var = tk.StringVar(value=current_theme_display)

        self.theme_combo = ttk.Combobox(
            self,
            textvariable=self.theme_var,
            values=list(theme_names.values()),
            state="readonly",
            width=12,
            font=("Segoe UI", 10),
            style="Themed.TCombobox",
        )
        self.theme_combo.pack(pady=(0, 10))
        self.theme_combo.bind("<<ComboboxSelected>>", self._on_theme_changed_combo)

        # Import/Export buttons
        io_label = tk.Label(
            self,
            text="Import/Export",
            font=("Segoe UI", 11, "bold"),
            bg=theme["bg"],
            fg=theme["text"]
        )
        io_label.pack(pady=(15, 5))

        io_frame = tk.Frame(self, bg=theme["bg"])
        io_frame.pack(fill=tk.X, padx=10, pady=5)

        ModernButton(
            io_frame,
            text="Export",
            command=self._call_callback("export"),
            variant="ghost",
            width=7
        ).pack(side=tk.LEFT, padx=(0, 5), fill=tk.X, expand=True)

        ModernButton(
            io_frame,
            text="Import",
            command=self._call_callback("import"),
            variant="ghost",
            width=7
        ).pack(side=tk.LEFT, padx=(5, 0), fill=tk.X, expand=True)

        # Settings
        settings_label = tk.Label(
            self,
            text="Settings",
            font=("Segoe UI", 11, "bold"),
            bg=theme["bg"],
            fg=theme["text"]
        )
        settings_label.pack(pady=(15, 5))

        self.sound_var = tk.BooleanVar(value=True)
        self.sound_check = tk.Checkbutton(
            self,
            text="Sound Effects",
            variable=self.sound_var,
            command=self._on_sound_toggle,
            font=("Segoe UI", 10),
            bg=theme["bg"],
            fg=theme["text"],
            selectcolor=theme["surface"],
            activebackground=theme["bg"],
            activeforeground=theme["text"]
        )
        self.sound_check.pack(pady=2)

        # Statistics button
        ModernButton(
            self,
            text="View Statistics",
            command=self._call_callback("stats"),
            variant="outline"
        ).pack(fill=tk.X, padx=10, pady=(10, 20))

    def _call_callback(self, action: str) -> Callable:
        """Create a callback wrapper"""
        def wrapper():
            if action in self.callbacks:
                self.callbacks[action]()
        return wrapper

    def _on_difficulty_changed(self, event=None):
        """Handle difficulty change"""
        difficulty = self.difficulty_var.get()
        self.stats_display.update_difficulty(difficulty)
        if "difficulty_changed" in self.callbacks:
            self.callbacks["difficulty_changed"](difficulty)

    def _on_theme_changed_combo(self, event=None):
        """Handle theme change from combobox"""
        selected_name = self.theme_var.get()
        theme_names = theme_manager.get_theme_display_names()

        # Find the theme key by display name
        chosen_key = None
        for key, name in theme_names.items():
            if name == selected_name:
                chosen_key = key
                break
        if chosen_key:
            theme_manager.set_theme(chosen_key)
            # Align display back to mapped name
            self.theme_var.set(theme_names.get(chosen_key, selected_name))

    def _on_sound_toggle(self):
        """Handle sound toggle"""
        if self.sound_var.get():
            sound_manager.enable()
        else:
            sound_manager.disable()

    def _on_theme_changed(self, new_theme):
        """Handle theme change"""
        self.config(bg=new_theme["bg"])

        # Keep combobox style updated with theme
        try:
            style = ttk.Style()
            style.configure(
                "Themed.TCombobox",
                fieldbackground=new_theme.get("surface", new_theme.get("bg", "white")),
                background=new_theme.get("surface", new_theme.get("bg", "white")),
                foreground=new_theme.get("text", "black"),
                arrowcolor=new_theme.get("text", "black"),
            )
        except tk.TclError:
            pass

        # Update all labels and frames
        for child in self.winfo_children():
            if isinstance(child, tk.Label):
                child.config(bg=new_theme["bg"], fg=new_theme["text"])
            elif isinstance(child, tk.Frame):
                child.config(bg=new_theme["bg"])
                for grandchild in child.winfo_children():
                    if isinstance(grandchild, tk.Label):
                        grandchild.config(bg=new_theme["bg"], fg=new_theme["text"])
            elif isinstance(child, tk.Checkbutton):
                child.config(
                    bg=new_theme["bg"],
                    fg=new_theme["text"],
                    selectcolor=new_theme["surface"],
                    activebackground=new_theme["bg"],
                    activeforeground=new_theme["text"]
                )

    def update_timer(self, minutes: int, seconds: int):
        """Update timer display"""
        self.stats_display.update_timer(minutes, seconds)

    def update_errors(self, errors: int, max_errors: int):
        """Update error counter"""
        self.stats_display.update_errors(errors, max_errors)

    def get_pencil_mode(self) -> bool:
        """Get pencil mode state"""
        return self.pencil_var.get()

    def set_pencil_mode(self, enabled: bool):
        """Set pencil mode state"""
        self.pencil_var.set(enabled)

    def get_difficulty(self) -> str:
        """Get selected difficulty"""
        return self.difficulty_var.get()

    def set_difficulty(self, difficulty: str):
        """Set difficulty"""
        self.difficulty_var.set(difficulty)
        self.stats_display.update_difficulty(difficulty)