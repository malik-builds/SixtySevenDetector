from ultralytics import YOLO
import collections
from typing import Generator, List, Union, Deque

# pose detector for 67 gesture
class SixtySevenDetector:
    
    # yolo pose indices
    WRIST_LEFT_INDEX = 9
    WRIST_RIGHT_INDEX = 10
    
    # tuning params
    MIN_MOVEMENT_PIXELS = 5.0  # min movement to count
    OSCILLATION_THRESHOLD = 3  # direction changes needed
    
    def __init__(self, model_name: str = 'yolo26n-pose.pt', history_size: int = 15):
        # load model and setup history
        self.model = YOLO(model_name)
        
        # Store last N wrist Y-positions to analyze movement patterns
        self.history: Deque[float] = collections.deque(maxlen=history_size)

    def detect(self, source: Union[int, str] = 0, show: bool = True) -> Generator:
        # run yolo stream
        return self.model(source=source, show=show, stream=True, imgsz=1080)

    def is_sixty_seven(self, result) -> bool:
        # check frame for 67 signature
        if result.keypoints is None or len(result.keypoints.xy) == 0:
            return False

        # get points for first person
        person_points = result.keypoints.xy[0]
        
        # check for enough points
        if person_points.shape[0] <= self.WRIST_RIGHT_INDEX:
            return False

        # get vertical wrist positions
        left_wrist_y = person_points[self.WRIST_LEFT_INDEX][1].item()
        right_wrist_y = person_points[self.WRIST_RIGHT_INDEX][1].item()
        
        # use avg height for tracking
        current_hands_y = (left_wrist_y + right_wrist_y) / 2
        self.history.append(current_hands_y)

        # wait for full history
        if len(self.history) < self.history.maxlen:
            return False

        return self._detect_oscillation()

    def _detect_oscillation(self) -> bool:
        # count direction changes in vertical movement
        direction_changes = 0
        previous_difference = 0.0
        
        for i in range(1, len(self.history)):
            vertical_delta = self.history[i] - self.history[i-1]
            
            # ignore jitter
            if abs(vertical_delta) > self.MIN_MOVEMENT_PIXELS:
                flipped = (vertical_delta > 0 and previous_difference < 0) or \
                          (vertical_delta < 0 and previous_difference > 0)
                
                if flipped:
                    direction_changes += 1
                
                previous_difference = vertical_delta

        return direction_changes >= self.OSCILLATION_THRESHOLD
