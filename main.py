import cv2
import time
import os
from src.detector import SixtySevenDetector
from src.action import MemeAction
from src.vision import VideoStream

# paths
SOUND_PATH = "assets/sound.mp3"
IMAGE_PATH = "assets/67_kid.jpg"

def run_67_detector():
    # init
    detector = SixtySevenDetector()
    action = MemeAction(SOUND_PATH)
    stream = VideoStream()

    total_67s = 0
    detection_times = []
    
    # overlay state
    show_image_until = 0
    kid_img = cv2.imread(IMAGE_PATH, cv2.IMREAD_UNCHANGED)

    print("\n" + "="*40)
    print("67-DETECTOR: MULTIMEDIA MODE ACTIVE")
    print("="*40)
    print("ACTION: Do the '67' gesture")
    print("EXIT: Press Ctrl+C to terminate\n")

    try:
        results = detector.detect(show=False)

        for frame_result in results:
            now = time.time()
            
            # check for detection
            if detector.is_sixty_seven(frame_result):
                action.trigger()
                total_67s += 1
                detection_times.append(now)
                show_image_until = now + 0.5 # show for 0.5s
            
            # metrics
            detection_times = [t for t in detection_times if now - t < 60]
            sixty_seven_per_minute = len(detection_times)

            # frame setup
            frame = frame_result.plot()
            
            # image overlay
            if kid_img is not None and now < show_image_until:
                h, w, _ = frame.shape
                # scale kid to 1/3 of frame height
                scale = (h / 3) / kid_img.shape[0]
                nw, nh = int(kid_img.shape[1] * scale), int(kid_img.shape[0] * scale)
                overlay = cv2.resize(kid_img, (nw, nh))
                
                # bottom right corner
                y1, y2 = h - nh - 20, h - 20
                x1, x2 = w - nw - 20, w - 20
                
                # handle transparency if possible
                if overlay.shape[2] == 4:
                    alpha = overlay[:, :, 3] / 255.0
                    for c in range(0, 3):
                        frame[y1:y2, x1:x2, c] = (alpha * overlay[:, :, c] +
                                                (1.0 - alpha) * frame[y1:y2, x1:x2, c])
                else:
                    frame[y1:y2, x1:x2] = overlay

            # stats overlay
            cv2.putText(frame, f"Total 67s: {total_67s}", (20, 40), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
            cv2.putText(frame, f"67s/min: {sixty_seven_per_minute}", (20, 80), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)

            cv2.imshow("67-Detector Analytics", frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
                
    except KeyboardInterrupt:
        print("\nShutdown requested.")
    except Exception as e:
        print(f"\nSystem error: {e}")
    finally:
        stream.release()
        print("Resources released. Goodbye!\n")

if __name__ == "__main__":
    run_67_detector()
