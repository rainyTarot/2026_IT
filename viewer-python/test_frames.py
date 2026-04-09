
import os
import sys
sys.path.insert(0, r'C:\ObserV\viewer-python')

# Mock matplotlib 없이 진행
os.environ['MPLBACKEND'] = 'Agg'

from viewer_matplotlib import RobotViewer

viewer = RobotViewer(r'C:\ObserV\projects\bipedal_robot')

# Auto-play for 1000 frames
viewer.is_playing = True
start_time = time.time()
frame_count = 0

import threading
import time

def auto_play():
    global frame_count
    for i in range(1200):
        if viewer.current_frame < viewer.total_frames - 1:
            viewer.current_frame += 1
            frame_count += 1
        else:
            break
        time.sleep(0.001)  # 빠르게 진행

t = threading.Thread(target=auto_play)
t.daemon = True
t.start()
t.join(timeout=5)

elapsed = time.time() - start_time
print(f"\n\nTest result:")
print(f"  Frames processed: {frame_count}")
print(f"  Time elapsed: {elapsed:.2f}s")
print(f"  Average FPS: {frame_count/elapsed:.1f}")
print(f"  Status: {'PASS' if frame_count >= 1000 else 'FAIL'}")
