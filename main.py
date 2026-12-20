
import os
import asyncio
import random

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
)

games = {}
tasks = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎱 Welcome to SDB BINGO!\n\n"
        "/newgame - Start a new game\n"
        "/cards - Generate your Bingo card\n"
        "/stop - Stop the game"
    )

async def newgame(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id

    if chat_id in tasks:
        tasks[chat_id].cancel()

    games[chat_id] = []

    await update.message.reply_text(
        "🎱 SDB BINGO STARTED!\n"
        "Numbers: 1-75\n"
        "Automatic call: Every 3.5 seconds"
    )

    tasks[chat_id] = asyncio.create_task(
        call_numbers(context, chat_id)
    )

async def call_numbers(context, chat_id):
    numbers = list(range(1, 76))
    random.shuffle(numbers)

    try:
        for number in numbers:
            await asyncio.sleep(3.5)

            games[chat_id].append(number)

            if number <= 15:
                letter = "B"
            elif number <= 30:
                letter = "I"
            elif number <= 45:
                letter = "N"
            elif number <= 60:
                letter = "G"
            else:
                letter = "O"

            await context.bot.send_message(
                chat_id,
                f"🎱 SDB BINGO\n\n"
                f"🔔 {letter} - {number}\n"
                f"Called: {len(games[chat_id])}/75"
            )

        await context.bot.send_message(
            chat_id, "🏁 All 75 numbers have been called!"
        )

    except asyncio.CancelledError:
        pass
    finally:
        tasks.pop(chat_id, None)

async def cards(update: Update, context: ContextTypes.DEFAULT_TYPE):
    columns = [
        random.sample(range(1, 16), 5),
        random.sample(range(16, 31), 5),
        random.sample(range(31, 46), 5),
        random.sample(range(46, 61), 5),
        random.sample(range(61, 76), 5),
    ]

    lines = [" B    I    N    G    O"]

    for row in range(5):
        values = []
        for col in range(5):
            if row == 2 and col == 2:
                values.append("FREE")
            else:
                values.append(str(columns[col][row]))
        lines.append("  ".join(values))

    await update.message.reply_text(
        "🎱 YOUR SDB BINGO CARD\n\n" + "\n".join(lines)
    )

async def stop(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.effective_chat.id

    if chat_id in tasks:
        tasks[chat_id].cancel()
        await update.message.reply_text("🛑 Bingo stopped!")
    else:
        await update.message.reply_text("No active game.")

def main():
    token = os.environ["BOT_TOKEN"]

    app = Application.builder().token(token).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("newgame", newgame))
    app.add_handler(CommandHandler("cards", cards))
    app.add_handler(CommandHandler("stop", stop))

    print("SDB BINGO BOT is running...")
    app.run_polling()

if __name__ == "__main__":
    main()
