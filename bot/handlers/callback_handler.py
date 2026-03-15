from telegram import Update
from telegram.ext import ContextTypes
from database.db_manager import db

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data

    # Скачивание материалов
    if data.startswith("download_"):
        from bot.handlers.student import handle_download
        # Передаем query, а не update.callback_query
        await handle_download(update, context, data.replace("download_", ""))
        return

    # Ответы на квиз
    if data.startswith("qa_") or data in ["qf", "qr", "bqt", "bm"]:
        from bot.handlers.quiz_player import handle_quiz_answer
        await handle_quiz_answer(update, context)
        return

    # Пагинация файлов
    if data.startswith("file_page_"):
        from bot.handlers.student import handle_file_pagination
        await handle_file_pagination(query, context, data)
        return

    # Остальные callback'и (ДЗ и т.д.)
    if data.startswith("answer_hw_"):
        from bot.handlers.student import handle_homework_answer_callback
        await handle_homework_answer_callback(query, context, data.replace("answer_hw_", ""))
    elif data.startswith("view_hw_"):
        from bot.handlers.student import handle_view_homework_callback
        await handle_view_homework_callback(query, context, data.replace("view_hw_", ""))