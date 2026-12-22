
from pathlib import Path
import tempfile
import shutil
import subprocess
import sys

import cv2
import numpy as np
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse
from starlette.background import BackgroundTask

app = FastAPI(title="Eye Animation API")

SCRIPT = Path(__file__).with_name("eye_animation.py")


@app.get("/")
def home():
    return {
        "status": "online",
        "message": "Eye Animation API is running!"
    }


@app.post("/generate")
def generate(file: UploadFile = File(...)):
    if not SCRIPT.exists():
        raise HTTPException(500, "Animation script not found.")

    data = file.file.read(10 * 1024 * 1024 + 1)

    if not data or len(data) > 10 * 1024 * 1024:
        raise HTTPException(400, "Image must be under 10 MB.")

    image = cv2.imdecode(
        np.frombuffer(data, np.uint8),
        cv2.IMREAD_COLOR
    )

    if image is None:
        raise HTTPException(400, "Invalid image.")

    work = Path(tempfile.mkdtemp())

    try:
        (work / "input.jpg.jpeg").write_bytes(data)

        script_copy = work / "eye_animation.py"
        shutil.copy2(SCRIPT, script_copy)

        result = subprocess.run(
            [sys.executable, str(script_copy)],
            cwd=str(work),
            capture_output=True,
            text=True,
            timeout=240
        )

        video = work / "eye_animation.mp4"

        if result.returncode != 0 or not video.exists():
            raise RuntimeError("Video generation failed.")

        return FileResponse(
            str(video),
            media_type="video/mp4",
            filename="eye_animation.mp4",
            background=BackgroundTask(
                shutil.rmtree, str(work), ignore_errors=True
            )
        )

    except subprocess.TimeoutExpired:
        shutil.rmtree(work, ignore_errors=True)
        raise HTTPException(504, "Video generation timed out.")

    except Exception:
        shutil.rmtree(work, ignore_errors=True)
        raise HTTPException(500, "Video generation failed.")
