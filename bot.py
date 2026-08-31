import os
import re
import asyncio
from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)
import yt_dlp

TOKEN = os.getenv("BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Instagram Downloader Bot-ലേക്ക് സ്വാഗതം!\n\n"
        "Instagram video/photo link ഇവിടെ അയക്കൂ."
    )

async def download_instagram(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text.strip()

    if not re.match(r"https?://(www\.)?instagram\.com/", url):
        await update.message.reply_text("❌ Valid Instagram link അയക്കൂ.")
        return

    msg = await update.message.reply_text("⏳ Download ചെയ്യുന്നു...")

    filename = f"download_{update.message.from_user.id}.%(ext)s"

    ydl_opts = {
        "outtmpl": filename,
        "format": "best",
        "noplaylist": True,
        "quiet": True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            file_path = ydl.prepare_filename(info)

        with open(file_path, "rb") as video:
            await update.message.reply_document(
                document=video,
                caption="✅ Download complete!"
            )

        os.remove(file_path)
        await msg.delete()

    except Exception:
        await msg.edit_text(
            "❌ Download ചെയ്യാൻ കഴിഞ്ഞില്ല.\n"
            "Link public ആണെന്ന് ഉറപ്പാക്കൂ."
        )

def main():
    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, download_instagram)
    )

    print("Bot started...")
    app.run_polling()

if __name__ == "__main__":
    main()
