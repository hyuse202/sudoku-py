"""
Sound effects system for the Sudoku game.
"""
import threading
import time
from typing import Optional
import sys


class SoundManager:
    """Manages sound effects using system beeps and tones"""
    
    def __init__(self):
        self.enabled = True
        self._sound_cache = {}
    
    def enable(self):
        """Enable sound effects"""
        self.enabled = True
    
    def disable(self):
        """Disable sound effects"""
        self.enabled = False
    
    def toggle(self):
        """Toggle sound effects"""
        self.enabled = not self.enabled
    
    def play_click(self):
        """Play cell click sound"""
        if self.enabled:
            self._play_beep(800, 50)
    
    def play_number_input(self):
        """Play number input sound"""
        if self.enabled:
            self._play_beep(1000, 100)
    
    def play_error(self):
        """Play error sound"""
        if self.enabled:
            self._play_error_sequence()
    
    def play_hint(self):
        """Play hint sound"""
        if self.enabled:
            self._play_ascending_tone()
    
    def play_success(self):
        """Play success/completion sound"""
        if self.enabled:
            self._play_success_sequence()
    
    def play_button_click(self):
        """Play button click sound"""
        if self.enabled:
            self._play_beep(600, 80)
    
    def play_pencil_mark(self):
        """Play pencil mark sound"""
        if self.enabled:
            self._play_beep(400, 60)
    
    def play_clear(self):
        """Play clear/delete sound"""
        if self.enabled:
            self._play_beep(300, 120)
    
    def play_new_game(self):
        """Play new game sound"""
        if self.enabled:
            self._play_new_game_sequence()
    
    def _play_beep(self, frequency: int, duration: int):
        """Play a simple beep sound"""
        def beep():
            try:
                if sys.platform.startswith('win'):
                    import winsound
                    winsound.Beep(frequency, duration)
                elif sys.platform.startswith('darwin'):  # macOS
                    import os
                    os.system(f'osascript -e "beep {frequency//100}"')
                else:  # Linux
                    import os
                    # Use system bell or speaker-test if available
                    os.system('echo -e "\a"')
            except:
                # Fallback to system bell
                print('\a', end='', flush=True)
        
        threading.Thread(target=beep, daemon=True).start()
    
    def _play_error_sequence(self):
        """Play error sound sequence"""
        def error_sound():
            frequencies = [200, 150, 100]
            for freq in frequencies:
                self._play_beep(freq, 100)
                time.sleep(0.05)
        
        threading.Thread(target=error_sound, daemon=True).start()
    
    def _play_success_sequence(self):
        """Play success sound sequence"""
        def success_sound():
            frequencies = [523, 659, 784, 1047]  # C, E, G, C (major chord)
            for freq in frequencies:
                self._play_beep(freq, 200)
                time.sleep(0.1)
        
        threading.Thread(target=success_sound, daemon=True).start()
    
    def _play_ascending_tone(self):
        """Play ascending tone for hints"""
        def ascending_sound():
            frequencies = [400, 500, 600]
            for freq in frequencies:
                self._play_beep(freq, 80)
                time.sleep(0.05)
        
        threading.Thread(target=ascending_sound, daemon=True).start()
    
    def _play_new_game_sequence(self):
        """Play new game sound sequence"""
        def new_game_sound():
            frequencies = [261, 329, 392, 523]  # C, E, G, C
            for freq in frequencies:
                self._play_beep(freq, 150)
                time.sleep(0.08)
        
        threading.Thread(target=new_game_sound, daemon=True).start()


# Global sound manager instance
sound_manager = SoundManager()