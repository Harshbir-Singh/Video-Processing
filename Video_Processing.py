from pynq.overlays.base import BaseOverlay
from pynq.lib.video import *
import cv2
import numpy as np
import os
import time

os.environ["OPENCV_LOG_LEVEL"]="SILENT"

base = BaseOverlay("base.bit")

frame_width = 1280
frame_height = 720
hdmi_mode = VideoMode(frame_width, frame_height, 24)
hdmi_out = base.video.hdmi_out
hdmi_out.configure(hdmi_mode, PIXEL_BGR)
hdmi_out.start()
print("HDMI output started")

videoIn = cv2.VideoCapture(0)
videoIn.set(cv2.CAP_PROP_FRAME_WIDTH, frame_width)
videoIn.set(cv2.CAP_PROP_FRAME_HEIGHT, frame_height)

if not videoIn.isOpened():
    raise RuntimeError("Camera not found or failed to open.")
print("Camera initialized.")

try:
    print("Streaming to HDMI...")
    while True:
        ret, frame = videoIn.read()
        if ret:
            outframe = hdmi_out.newframe() 
            if(base.buttons[0].read()):
                edges = cv2.Canny(frame, 100, 110)     
                edges_bgr = cv2.cvtColor(edges, cv2.COLOR_GRAY2BGR)
                outframe[:] = edges_bgr
                hdmi_out.writeframe(outframe)
            elif(base.buttons[1].read()):
                
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                inverted = 255 - gray
                inverted_bgr = cv2.cvtColor(inverted, cv2.COLOR_GRAY2BGR)
                outframe[:] = inverted_bgr
                hdmi_out.writeframe(outframe)
                
            elif(base.buttons[2].read()):
            
                sepia_kernel = np.array([
                    [0.272, 0.534, 0.131],
                    [0.349, 0.686, 0.168],
                    [0.393, 0.769, 0.189]
                ], dtype=np.float32)

                sepia = cv2.transform(frame, sepia_kernel)
                sepia = np.clip(sepia, 0, 255).astype(np.uint8)
                outframe[:] = sepia
                hdmi_out.writeframe(outframe)
                
            elif(base.buttons[3].read()): 
                hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
                outframe[:] = hsv
                hdmi_out.writeframe(outframe)
            else:
                outframe[:] = frame
                hdmi_out.writeframe(outframe)
            
        else:
            print("Camera frame read failed.")
except KeyboardInterrupt:
    print("Streaming stopped by user.")
finally:
    videoIn.release()
    hdmi_out.stop()
    print("Resources released.")
