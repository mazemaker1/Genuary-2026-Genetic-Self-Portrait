import os
import numpy as np
import cv2

def make_video(frames, filename, framerate = 24, last_frame_hold = 0):
    if not filename.endswith('.mp4'):
        filename += '.mp4'
    size = frames[0].size
    fourcc = cv2.VideoWriter_fourcc(*'avc1')    
    video = cv2.VideoWriter(filename,fourcc, framerate, size)
    for frame in frames:
        frame_array = np.array(frame)
        if frame_array.ndim == 3:
            mode = cv2.COLOR_RGB2BGR
        else:
            mode = cv2.COLOR_GRAY2BGR
        frame_array_bgr = cv2.cvtColor(frame_array, mode)
        video.write(frame_array_bgr)
    for _ in range(last_frame_hold):
        video.write(frame_array_bgr)
    video.release()

def make_video_from_saved_pics(directory, filename, framerate = 24, last_frame_hold = 0):
    if not filename.endswith('.mp4'):
        filename += '.mp4'
    frame_files = os.listdir(directory)
    frame = cv2.imread(os.path.join(directory, frame_files[0]))
    size = (frame.shape[1], frame.shape[0])
    fourcc = cv2.VideoWriter_fourcc(*'avc1')    
    video = cv2.VideoWriter(filename,fourcc, framerate, size)
    for file in frame_files:
        frame = cv2.imread(os.path.join(directory, file))
        video.write(frame)
    for _ in range(last_frame_hold):
        video.write(frame)
    video.release()
