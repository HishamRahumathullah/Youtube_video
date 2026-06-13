from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
import os

def get_bot_config():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    chat_id = os.getenv("YOUR_CHAT_ID")
    if chat_id:
        try:
            chat_id = int(chat_id)
        except ValueError:
            print(f"Invalid YOUR_CHAT_ID: {chat_id}")
            chat_id = None
    return token, chat_id

async def send_for_approval(video_path, thumb_path, script_data):
    token, chat_id = get_bot_config()
    if not token or not chat_id:
        print("Telegram configuration missing. Skipping approval message.")
        return

    app = Application.builder().token(token).build()

    caption = (
        f"📹 *{script_data['title']}*\n\n"
        f"📝 {script_data['hook']}\n\n"
        f"⏱️ ~{script_data.get('duration', '60')} seconds\n\n"
        f"Choose an action:"
    )

    keyboard = InlineKeyboardMarkup([
        [InlineKeyboardButton("✅ Upload to YouTube", callback_data="upload")],
        [InlineKeyboardButton("❌ Skip Today", callback_data="skip")],
        [InlineKeyboardButton("✏️ Edit Script", callback_data="edit")]
    ])

    async with app:
        with open(video_path, 'rb') as v, open(thumb_path, 'rb') as t:
            await app.bot.send_video(
                chat_id=chat_id,
                video=v,
                thumbnail=t,
                caption=caption,
                parse_mode="Markdown",
                reply_markup=keyboard
            )

async def backup_to_telegram(video_path):
    """Sends video to your own Saved Messages as free cloud storage."""
    token, chat_id = get_bot_config()
    if not token or not chat_id:
        return

    app = Application.builder().token(token).build()
    async with app:
        with open(video_path, 'rb') as f:
            await app.bot.send_video(
                chat_id=chat_id,
                video=f,
                caption=f"📦 Backup: {os.path.basename(video_path)}"
            )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "upload":
        await query.edit_message_caption(
            caption="✅ Ready!\n\n"
                    "Click to open YouTube Studio:\n"
                    "https://studio.youtube.com/videos/upload\n\n"
                    "Title and description are copied below 👇",
            reply_markup=None
        )
        # Send metadata as a separate message for easy copy-paste
        caption = query.message.caption or ""
        title = caption.split('\n')[0].replace('📹 ', '').strip('*')
        await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=f"**Title:**\n{title}\n\n"
                 f"**Description:**\nAuto-generated video. #Shorts #AI"
        )

    elif query.data == "skip":
        await query.edit_message_caption(
            caption="❌ Skipped. Video archived. See you tomorrow!",
            reply_markup=None
        )

    elif query.data == "edit":
        await query.edit_message_caption(
            caption="✏️ Reply to this message with your edited script.\n"
                    "Format: TITLE | HOOK | POINT1 | POINT2 | POINT3 | CTA",
            reply_markup=None
        )

def run_bot():
    token, _ = get_bot_config()
    if not token:
        print("TELEGRAM_BOT_TOKEN not set.")
        return
    app = Application.builder().token(token).build()
    app.add_handler(CallbackQueryHandler(button_handler))
    app.run_polling()
