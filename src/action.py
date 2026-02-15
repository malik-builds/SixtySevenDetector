import subprocess
import os
import time

# plays sound effect on 67
class MemeAction:
    
    def __init__(self, sound_path: str = "assets/sound.mp3", sound_cooldown: float = 10.0):
        self.sound_path = sound_path
        self.sound_cooldown = sound_cooldown
        self.last_sound_time = 0.0

    def trigger(self) -> bool:
        # play sound if cooldown done
        now = time.time()
        if now - self.last_sound_time > self.sound_cooldown:
            if os.path.exists(self.sound_path):
                subprocess.Popen(["afplay", self.sound_path])
                self.last_sound_time = now
        
        # always return true for visual overlay
        print("67! 67! 67!")
        return True
