import time
import cv2
from typing import Union

# manages camera and fps
class VideoStream:
    
    def __init__(self, capture_source: Union[int, str] = 0):
        # init camera
        self.capture = cv2.VideoCapture(capture_source)
        self.last_frame_time = time.time()

    def get_and_update_fps(self) -> int:
        # calc fps since last frame
        current_time = time.time()
        delta_time = current_time - self.last_frame_time
        
        if delta_time == 0:
            return 0
            
        fps = 1.0 / delta_time
        self.last_frame_time = current_time
        return int(fps)

    def release(self) -> None:
        # shut down camera
        self.capture.release()
        cv2.destroyAllWindows()
