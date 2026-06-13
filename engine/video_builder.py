from moviepy import VideoFileClip, ImageClip, TextClip, AudioFileClip, concatenate_videoclips, CompositeVideoClip
import requests
import os

def download_media(url, save_dir="assets/temp"):
    os.makedirs(save_dir, exist_ok=True)
    ext = url.split('.')[-1].split('?')[0]
    if ext not in ['mp4', 'jpg', 'jpeg', 'png']:
        ext = 'jpg'
    path = os.path.join(save_dir, f"media_{hash(url) % 10000}.{ext}")

    try:
        response = requests.get(url, timeout=20)
        response.raise_for_status()
        with open(path, 'wb') as f:
            f.write(response.content)
        return path
    except Exception as e:
        print(f"Error downloading {url}: {e}")
        return None

def build_video(script_data, voice_path, media_urls, output="output/pending/video.mp4"):
    os.makedirs(os.path.dirname(output), exist_ok=True)
    clips = []
    segment_duration = 5  # seconds per visual

    for url in media_urls[:6]:  # Max 6 visuals for ~30s base
        local_path = download_media(url)
        if not local_path:
            continue

        ext = local_path.split('.')[-1].lower()

        try:
            if ext in ['mp4', 'mov']:
                clip = VideoFileClip(local_path).subclip(0, segment_duration).resized(height=720)
            else:
                clip = ImageClip(local_path).with_duration(segment_duration).resized(height=720)
            clips.append(clip)
        except Exception as e:
            print(f"Error processing clip {local_path}: {e}")

    if not clips:
        raise ValueError("No valid media clips found to build video.")

    # Concatenate visuals
    video = concatenate_videoclips(clips, method="compose")

    # Add voiceover
    audio = AudioFileClip(voice_path)
    # The video duration should ideally match the audio duration
    video = video.with_audio(audio)
    if video.duration > audio.duration:
        video = video.subclip(0, audio.duration)
    elif video.duration < audio.duration:
        video = video.with_duration(audio.duration)

    # Add title overlay (first 3 seconds)
    try:
        title = TextClip(
            text=script_data["title"],
            font_size=60,
            color='white',
            stroke_color='black',
            stroke_width=3,
            font='Arial-Bold'
        ).with_position('center').with_duration(3).with_fadeout(1)
        final = CompositeVideoClip([video, title])
    except Exception as e:
        print(f"TextClip failed (probably ImageMagick not installed or MoviePy 2.x changes): {e}")
        final = video

    final.write_videofile(output, fps=24, codec="libx264", audio_codec="aac", threads=4)

    # Cleanup temp files
    for f in os.listdir("assets/temp"):
        if f.startswith("media_"):
            try:
                os.remove(os.path.join("assets/temp", f))
            except:
                pass

    return output
