import asyncio
import os
import cv2
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, StreamingResponse
from reactor_sdk import Reactor, ReactorStatus
from dotenv import load_dotenv

# Load environment variables from .env file automatically
load_dotenv()

API_KEY = os.getenv("REACTOR_API_KEY", "")

app = FastAPI()

# Global variable to hold the latest JPEG-encoded bytes
latest_frame_bytes = None

async def generate_mjpeg_frames():
    global latest_frame_bytes
    while True:
        if latest_frame_bytes is not None:
            yield (
                b"--frame\r\n"
                b"Content-Type: image/jpeg\r\n\r\n" + latest_frame_bytes + b"\r\n"
            )
        await asyncio.sleep(0.03)  # ~30 fps tick rate

@app.get("/", response_class=HTMLResponse)
async def index():
    return """
    <!DOCTYPE html>
    <html>
    <head><title>Helios Live Stream</title></head>
    <body style="background:#111; color:#fff; text-align:center; font-family:sans-serif; padding-top:20px;">
        <h1>Helios Live Stream</h1>
        <img src="/video_feed" width="1280" style="border: 2px solid #333; border-radius: 8px;" />
    </body>
    </html>
    """

import cv2
import numpy as np

def check_warehouse_safety(frame: np.ndarray):
    """
    Simple safety check: Detects if there is high-contrast movement 
    or a specific color warning zone trigger in the frame.
    """
    # frame is (H, W, 3) RGB NumPy array
    
    # 1. Convert RGB to HSV for easy color masking (e.g., detecting bright hazard yellow/orange)
    hsv = cv2.cvtColor(frame, cv2.COLOR_RGB2HSV)
    
    # Define range for warning colors (like safety yellow/orange vests or markers)
    lower_warning = np.array([20, 100, 100])
    upper_warning = np.array([30, 255, 255])
    mask = cv2.inRange(hsv, lower_warning, upper_warning)
    
    # Count pixels matching the hazard color
    hazard_pixel_count = np.count_nonzero(mask)
    
    # 2. Check for overall frame brightness anomaly (e.g., sudden flash or fire hazard proxy)
    gray = cv2.cvtColor(frame, cv2.COLOR_RGB2GRAY)
    mean_brightness = np.mean(gray)
    
    # Simple trigger rules
    safety_alert = False
    alert_reason = ""
    
    if hazard_pixel_count > 5000: # Threshold for hazard presence
        safety_alert = True
        alert_reason = "Hazard/Warning zone marker detected"
    elif mean_brightness > 180:
        safety_alert = True
        alert_reason = "Abnormal brightness/flash detected"
        
    if safety_alert:
        print(f"🚨 SAFETY ALERT: {alert_reason}! (Brightness: {mean_brightness:.1f})")
    
    return safety_alert

@app.get("/video_feed")
async def video_feed():
    return StreamingResponse(
        generate_mjpeg_frames(),
        media_type="multipart/x-mixed-replace; boundary=frame"
    )

async def init_reactor():
    global latest_frame_bytes
    reactor = Reactor(
        model_name="reactor/helios",
        api_key=API_KEY,
    )

    @reactor.on_status(ReactorStatus.READY)
    async def on_ready(status):
        output = reactor.tracks.with_direction("recvonly").with_kind("video").one()

        @output.on_frame
        def on_frame(frame):
            global latest_frame_bytes
                    # Run our lightweight safety inspection rule
            is_unsafe = check_warehouse_safety(frame)
            
            if is_unsafe:
                # Optionally save snapshot of the safety violation
                bgr_alert = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                cv2.imwrite("safety_violation.jpg", bgr_alert)

            # Encode and stream to browser as usual
            bgr_frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
            success, encoded = cv2.imencode('.jpg', bgr_frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
            if success:
                latest_frame_bytes = encoded.tobytes()

        #await reactor.send_command("set_prompt", {"prompt": "A futuristic high-voltage smart substation view"})
        #await reactor.send_command("set_prompt", {"prompt": "A dense underwater coral reef with swimming sharks"})
        await reactor.send_command("set_prompt", {"prompt": "A futuristic automated fulfillment center featuring robotic arms sorting packages, vertical automated storage and retrieval systems (ASRS), and soft ambient blue LED lighting. A modern smart warehouse floor showing collaborative industrial robotic arms operating alongside digital twin AR overlay grids and automated safety perimeter scanners."})
        await reactor.send_command("start", {})

    await reactor.connect()

@app.on_event("startup")
async def startup_event():
    asyncio.create_task(init_reactor())

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)