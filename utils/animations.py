"""
Animation utilities for smooth UI transitions and effects.
"""
import tkinter as tk
import math
from typing import Callable, Any, Optional


class Animator:
    """Handles smooth animations for UI elements"""
    
    def __init__(self, widget: tk.Widget):
        self.widget = widget
        self.active_animations = {}
    
    def animate_color(self, from_color: str, to_color: str, duration: int = 500, 
                     callback: Optional[Callable] = None):
        """Animate color transition"""
        animation_id = f"color_{id(self)}"
        
        # Cancel existing color animation
        if animation_id in self.active_animations:
            self.widget.after_cancel(self.active_animations[animation_id])
        
        start_time = self.widget.tk.call('clock', 'milliseconds')
        
        def update_color():
            current_time = self.widget.tk.call('clock', 'milliseconds')
            elapsed = current_time - start_time
            progress = min(elapsed / duration, 1.0)
            
            # Ease-out cubic function for smooth animation
            eased_progress = 1 - (1 - progress) ** 3
            
            # Interpolate between colors
            current_color = self._interpolate_color(from_color, to_color, eased_progress)
            
            try:
                self.widget.config(bg=current_color)
            except tk.TclError:
                return
            
            if progress < 1.0:
                self.active_animations[animation_id] = self.widget.after(16, update_color)
            else:
                if animation_id in self.active_animations:
                    del self.active_animations[animation_id]
                if callback:
                    callback()
        
        update_color()
    
    def animate_scale(self, from_scale: float, to_scale: float, duration: int = 300,
                     callback: Optional[Callable] = None):
        """Animate scale transformation"""
        animation_id = f"scale_{id(self)}"
        
        if animation_id in self.active_animations:
            self.widget.after_cancel(self.active_animations[animation_id])
        
        start_time = self.widget.tk.call('clock', 'milliseconds')
        try:
            original_font = self.widget.cget('font')
        except tk.TclError:
            original_font = None
        
        def update_scale():
            current_time = self.widget.tk.call('clock', 'milliseconds')
            elapsed = current_time - start_time
            progress = min(elapsed / duration, 1.0)
            
            # Ease-out back function for bouncy effect
            eased_progress = self._ease_out_back(progress)
            
            current_scale = from_scale + (to_scale - from_scale) * eased_progress
            
            if original_font is not None:
                try:
                    if hasattr(self.widget, 'config'):
                        # Scale font size for text elements
                        if isinstance(original_font, tuple):
                            family, size = original_font[:2]
                            new_size = max(1, int(size * current_scale))
                            self.widget.config(font=(family, new_size))
                        elif isinstance(original_font, str):
                            # Parse font string and scale
                            parts = original_font.split()
                            if len(parts) >= 2:
                                try:
                                    size = int(parts[1])
                                    new_size = max(1, int(size * current_scale))
                                    parts[1] = str(new_size)
                                    self.widget.config(font=' '.join(parts))
                                except (ValueError, IndexError):
                                    pass
                except tk.TclError:
                    return
            
            if progress < 1.0:
                self.active_animations[animation_id] = self.widget.after(16, update_scale)
            else:
                if animation_id in self.active_animations:
                    del self.active_animations[animation_id]
                if callback:
                    callback()
        
        update_scale()
    
    def pulse(self, color: str, duration: int = 1000, cycles: int = 1):
        """Create a pulsing effect"""
        original_color = self.widget.cget('bg')
        
        def pulse_cycle(remaining_cycles):
            if remaining_cycles <= 0:
                return
            
            # Pulse to color and back
            self.animate_color(original_color, color, duration // 4, 
                             lambda: self.animate_color(color, original_color, duration // 4,
                                                       lambda: pulse_cycle(remaining_cycles - 1)))
        
        pulse_cycle(cycles)
    
    def shake(self, intensity: int = 5, duration: int = 500):
        """Create a shake effect"""
        animation_id = f"shake_{id(self)}"
        
        if animation_id in self.active_animations:
            self.widget.after_cancel(self.active_animations[animation_id])
        
        start_time = self.widget.tk.call('clock', 'milliseconds')
        original_relief = self.widget.cget('relief')
        
        def update_shake():
            current_time = self.widget.tk.call('clock', 'milliseconds')
            elapsed = current_time - start_time
            progress = min(elapsed / duration, 1.0)
            
            if progress < 1.0:
                # Create oscillation effect
                shake_amount = intensity * (1 - progress) * math.sin(progress * 20)
                
                try:
                    # Simulate shake with relief changes
                    relief = 'raised' if shake_amount > 0 else 'sunken'
                    self.widget.config(relief=relief, bd=abs(int(shake_amount)) + 1)
                except tk.TclError:
                    return
                
                self.active_animations[animation_id] = self.widget.after(16, update_shake)
            else:
                try:
                    self.widget.config(relief=original_relief, bd=1)
                except tk.TclError:
                    pass
                if animation_id in self.active_animations:
                    del self.active_animations[animation_id]
        
        update_shake()
    
    def fade_in(self, duration: int = 500, callback: Optional[Callable] = None):
        """Fade in animation"""
        # For tkinter, we'll simulate fade with color transition
        bg = self.widget.cget('bg')
        fade_color = self._lighten_color(bg, 0.9)
        self.widget.config(bg=fade_color)
        self.animate_color(fade_color, bg, duration, callback)
    
    def fade_out(self, duration: int = 500, callback: Optional[Callable] = None):
        """Fade out animation"""
        bg = self.widget.cget('bg')
        fade_color = self._lighten_color(bg, 0.9)
        self.animate_color(bg, fade_color, duration, callback)
    
    def _interpolate_color(self, color1: str, color2: str, t: float) -> str:
        """Interpolate between two colors"""
        try:
            # Convert colors to RGB
            rgb1 = self.widget.winfo_rgb(color1)
            rgb2 = self.widget.winfo_rgb(color2)
            
            # Interpolate each channel
            r = int(rgb1[0] + (rgb2[0] - rgb1[0]) * t)
            g = int(rgb1[1] + (rgb2[1] - rgb1[1]) * t)
            b = int(rgb1[2] + (rgb2[2] - rgb1[2]) * t)
            
            # Convert back to hex
            return f"#{r//256:02x}{g//256:02x}{b//256:02x}"
        except tk.TclError:
            return color2 if t > 0.5 else color1
    
    def _lighten_color(self, color: str, factor: float) -> str:
        """Lighten a color by a factor"""
        try:
            rgb = self.widget.winfo_rgb(color)
            white_rgb = self.widget.winfo_rgb('white')
            
            r = int(rgb[0] + (white_rgb[0] - rgb[0]) * factor)
            g = int(rgb[1] + (white_rgb[1] - rgb[1]) * factor)
            b = int(rgb[2] + (white_rgb[2] - rgb[2]) * factor)
            
            return f"#{r//256:02x}{g//256:02x}{b//256:02x}"
        except tk.TclError:
            return color
    
    def _ease_out_back(self, t: float) -> float:
        """Ease-out back timing function"""
        c1 = 1.70158
        c3 = c1 + 1
        return 1 + c3 * math.pow(t - 1, 3) + c1 * math.pow(t - 1, 2)
    
    def stop_all(self):
        """Stop all active animations"""
        for animation_id in list(self.active_animations.keys()):
            self.widget.after_cancel(self.active_animations[animation_id])
        self.active_animations.clear()


class AnimationManager:
    """Global animation manager for coordinating multiple animations"""
    
    def __init__(self):
        self.animators = {}
    
    def get_animator(self, widget: tk.Widget) -> Animator:
        """Get or create animator for widget"""
        widget_id = id(widget)
        if widget_id not in self.animators:
            self.animators[widget_id] = Animator(widget)
        return self.animators[widget_id]
    
    def animate_sequence(self, sequence: list, delay: int = 100):
        """Animate a sequence of widgets with staggered timing"""
        def animate_next(index):
            if index < len(sequence):
                widget, animation_type, *args = sequence[index]
                animator = self.get_animator(widget)
                
                if animation_type == 'color':
                    animator.animate_color(*args)
                elif animation_type == 'scale':
                    animator.animate_scale(*args)
                elif animation_type == 'pulse':
                    animator.pulse(*args)
                elif animation_type == 'shake':
                    animator.shake(*args)
                elif animation_type == 'fade_in':
                    animator.fade_in(*args)
                elif animation_type == 'fade_out':
                    animator.fade_out(*args)
                
                # Schedule next animation
                if index + 1 < len(sequence):
                    widget.after(delay, lambda: animate_next(index + 1))
        
        if sequence:
            animate_next(0)
    
    def cleanup(self, widget: tk.Widget):
        """Clean up animator for destroyed widget"""
        widget_id = id(widget)
        if widget_id in self.animators:
            self.animators[widget_id].stop_all()
            del self.animators[widget_id]


# Global animation manager instance
animation_manager = AnimationManager()