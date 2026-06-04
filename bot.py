import os
import random

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

TOKEN = os.getenv("TOKEN")

# 👨‍👩‍👧 батьки
parents = {"Mafey_Alexx", "MatienkoLulu"}

# 👧 діти + клас
kids = {
    "veronichka_anime": 5,
    "zuzu_cat45": 4
}

# 📦 дані
tasks_data = {}   # задачі + відповіді
scores = {}       # бали


# ---------------- TASK GENERATOR ----------------
def generate_task(level):
    if level == 4:
        a = random.randint(100, 999)
        b = random.randint(100, 999)
        return f"{a} + {b}", a + b

    if level == 5:
        a = random.randint(1000, 9999)
        b = random.randint(1000, 9999)
        return f"{a} + {b}", a + b


# ---------------- START ----------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user.username

    if user in kids:
        await update.message.reply_text(
            "📚 Напиши /tasks щоб отримати задачі"
        )
    elif user in parents:
        await update.message.reply_text(
            "👨‍👩‍👧 Батьківський доступ\n"
            "/stats - перегляд балів"
        )
    else:
        await update.message.reply_text("⛔ Нема доступу")


# ---------------- TASKS ----------------
async def tasks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user.username

    if user not in kids:
        await update.message.reply_text("⛔ Тільки для дітей")
        return

    level = kids[user]

    tasks_list = []
    answers = []

    for _ in range(4):
        t, a = generate_task(level)
        tasks_list.append(t)
        answers.append(a)

    tasks_data[user] = {
        "tasks": tasks_list,
        "answers": answers,
        "index": 0
    }

    scores.setdefault(user, 0)

    msg = "📚 Задачі:\n\n"
    for i, t in enumerate(tasks_list, 1):
        msg += f"{i}) {t} = ?\n"

    msg += "\n✍️ Надсилай відповіді по черзі"

    await update.message.reply_text(msg)


# ---------------- ANSWERS ----------------
async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user.username

    if user not in kids:
        return

    if user not in tasks_data:
        await update.message.reply_text("Спочатку /tasks")
        return

    try:
        answer = int(update.message.text)
    except:
        await update.message.reply_text("Введи число")
        return

    data = tasks_data[user]
    idx = data["index"]

    if idx >= 4:
        await update.message.reply_text("Задачі вже завершені. Напиши /tasks")
        return

    correct = data["answers"][idx]

    if answer == correct:
        scores[user] += 1
        reply = "✅ Правильно!"
    else:
        reply = f"❌ Неправильно. Правильна відповідь: {correct}"

    data["index"] += 1

    await update.message.reply_text(reply)

    # якщо завершив всі задачі
    if data["index"] == 4:
        await update.message.reply_text(
            f"🎯 Результат: {scores[user]} / 4"
        )


# ---------------- STATS ----------------
async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user.username

    if user not in parents:
        await update.message.reply_text("⛔ Нема доступу")
        return

    msg = "📊 Бали:\n\n"

    for k in kids:
        msg += f"{k}: {scores.get(k, 0)}\n"

    await update.message.reply_text(msg)


# ---------------- MAIN ----------------
def main():
    if not TOKEN:
        raise ValueError("TOKEN не знайдено")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("tasks", tasks))
    app.add_handler(CommandHandler("stats", stats))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    print("Bot started")

app.run_polling(drop_pending_updates=True)


if __name__ == "__main__":
    main()