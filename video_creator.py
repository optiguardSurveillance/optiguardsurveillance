import os
import subprocess
from datetime import datetime

FFMPEG_PATH = r"C:\ffmpeg\bin\ffmpeg.exe"
VIDEO_FOLDER = "static/videos"

def create_video_from_images(image_paths, fps=2):
    if not image_paths:
        print("❌ No images for video")
        return None

    os.makedirs(VIDEO_FOLDER, exist_ok=True)

    output_name = f"event_{datetime.now().strftime('%Y%m%d_%H%M%S')}.mp4"
    output_path = os.path.join(VIDEO_FOLDER, output_name).replace("\\", "/")

    # Create FFmpeg input list
    list_file = "frames.txt"
    with open(list_file, "w") as f:
        for img in image_paths:
            f.write(f"file '{img}'\n")
            f.write(f"duration {1/fps}\n")

    print("🎬 Running FFmpeg...")

    cmd = [
        FFMPEG_PATH,
        "-y",
        "-f", "concat",
        "-safe", "0",
        "-i", list_file,
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        output_path
    ]

    result = subprocess.run(cmd, capture_output=True, text=True)

    if result.returncode != 0:
        print("❌ FFmpeg error:")
        print(result.stderr)
        return None

    print("🎥 Video created:", output_path)
    return output_path
