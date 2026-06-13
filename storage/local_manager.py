import os
import shutil

def archive_video(video_path, status="published"):
    archive_dir = os.path.join("output", "archive", status)
    os.makedirs(archive_dir, exist_ok=True)
    shutil.move(video_path, os.path.join(archive_dir, os.path.basename(video_path)))

def cleanup_temp():
    temp_dir = "assets/temp"
    if os.path.exists(temp_dir):
        for f in os.listdir(temp_dir):
            file_path = os.path.join(temp_dir, f)
            try:
                if os.path.isfile(file_path):
                    os.unlink(file_path)
                elif os.path.isdir(file_path):
                    shutil.rmtree(file_path)
            except Exception as e:
                print(f"Failed to delete {file_path}. Reason: {e}")
