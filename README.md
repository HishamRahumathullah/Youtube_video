# Actually Free AI YouTube Video Agent

This agent automates the creation of YouTube Shorts using 100% free tools.

## Setup

1. **Install Dependencies:**
   ```bash
   pip install moviepy pillow edge-tts python-telegram-bot requests
   ```

2. **Ollama Setup:**
   Install Ollama and pull the Phi-3 model:
   ```bash
   ollama pull phi3
   ```

3. **Environment Variables:**
   Create a `.env` file or export the following:
   ```bash
   export TELEGRAM_BOT_TOKEN="your_bot_token"
   export YOUR_CHAT_ID="your_chat_id"
   export PEXELS_API_KEY="your_pexels_key"
   export GROQ_API_KEY="your_groq_key" # Optional fallback
   ```

4. **Configuration:**
   - Add topics to `config/topics.json`.
   - Add a background image to `assets/templates/thumb_bg.jpg` (optional).
   - Add a bold font to `assets/fonts/` (optional).

## Usage

Run the main orchestrator:
```bash
python main.py
```

Run the Telegram bot for approval handling:
```bash
python bot/telegram_bot.py
```

## Structure

- `engine/`: AI, Media, Voice, and Video generation logic.
- `bot/`: Telegram bot for approval workflow.
- `config/`: Configuration files and topic queue.
- `assets/`: Templates, fonts, and temporary files.
- `output/`: Pending and archived videos.
