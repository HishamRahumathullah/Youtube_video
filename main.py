import os
import json
import asyncio
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from engine.script_gen import generate_script
from engine.safety_check import safety_check
from engine.media_fetch import get_stock_media
from engine.tts_gen import generate_voice
from engine.video_builder import build_video
from engine.thumbnail_gen import generate_thumbnail
from bot.telegram_bot import send_for_approval, backup_to_telegram
from storage.local_manager import cleanup_temp

TOPICS_FILE = "config/topics.json"

def load_next_topic():
    if not os.path.exists(TOPICS_FILE):
        return "Daily Motivation"
    with open(TOPICS_FILE, 'r') as f:
        topics = json.load(f)
    if not topics:
        return "Daily Motivation"
    # Rotate: take first, move to end
    topic = topics.pop(0)
    topics.append(topic)
    with open(TOPICS_FILE, 'w') as f:
        json.dump(topics, f, indent=2)
    return topic

async def main():
    print(f"[{datetime.now()}] Starting daily video generation...")

    # 0. Cleanup
    cleanup_temp()

    # 1. Get topic
    topic = load_next_topic()
    print(f"Topic: {topic}")

    # 2. Generate script
    try:
        script = generate_script(topic)
    except Exception as e:
        print(f"Script generation failed: {e}")
        return

    # 3. Safety check
    full_text = " ".join([str(script.get(k, "")) for k in ["title", "hook", "point_1", "point_2", "point_3", "cta"]])
    safe, reason = safety_check(full_text)
    if not safe:
        print(f"SAFETY FAIL: {reason}")
        # In a real scenario, you might want to notify via Telegram here too
        return

    # 4. Fetch media
    print("Fetching media...")
    media_urls = get_stock_media(topic, media_type="videos", per_page=6)
    if len(media_urls) < 3:
        # Fallback to photos if not enough videos
        print("Not enough videos, fetching photos...")
        photo_urls = get_stock_media(topic, media_type="photos", per_page=6)
        media_urls.extend(photo_urls)

    if not media_urls:
        # Final fallback if Pexels fails completely
        print("No media found. Using placeholder logic or failing.")
        # For now, let's just use some placeholder images if we were to continue,
        # but better to fail if we want quality.
        return

    # 5. Generate voiceover
    print("Generating voiceover...")
    voice_text = f"{script['hook']}. {script['point_1']}. {script['point_2']}. {script['point_3']}. {script['cta']}"
    voice_path = await generate_voice(voice_text)

    # 6. Build video
    print("Building video...")
    try:
        video_path = build_video(script, voice_path, media_urls)
    except Exception as e:
        print(f"Video build failed: {e}")
        return

    # 7. Generate thumbnail
    print("Generating thumbnail...")
    thumb_path = generate_thumbnail(script["title"])

    # 8. Backup to Telegram
    print("Backing up to Telegram...")
    await backup_to_telegram(video_path)

    # 9. Send for approval
    print("Sending for approval...")
    await send_for_approval(video_path, thumb_path, script)

    print(f"[{datetime.now()}] Video ready for approval: {script['title']}")

if __name__ == "__main__":
    asyncio.run(main())
