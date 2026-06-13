import edge_tts
import asyncio
import os

async def generate_voice(text, output_path="assets/temp/voice.mp3"):
    # Ensure directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    communicate = edge_tts.Communicate(text, voice="en-US-AriaNeural")
    await communicate.save(output_path)
    return output_path
