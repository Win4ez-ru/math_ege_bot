#!/usr/bin/env python3
import logging
from keep_alive import keep_alive
from telegram import Update
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    filters, ContextTypes, CallbackQueryHandler, ConversationHandler
)

from config.settings import BOT_TOKEN, ADMIN_ID, UPLOADS_DIR
from bot.keyboards import get_main_keyboard, get_teacher_main_keyboard
from bot.handlers import start, student
from bot.handlers.teacher import main as teacher
from bot.handlers.callback_handler import handle_callback
from bot.handlers.homework_answers import handle_homework_answer
from bot.handlers.teacher_quiz_creator import (
    quiz_create_start, select_section, select_topic, input_question,
    add_photo, handle_bank_callback, input_custom_answer, handle_save_callback, cancel,
    SELECT_SECTION, SELECT_TOPIC, INPUT_QUESTION, ADD_PHOTO, SELECT_ANSWER, INPUT_CUSTOM_ANSWER, CONFIRM
)
from bot.handlers.quiz_player import handle_quiz_answer
from database.db_manager import db

keep_alive()

# Настройка логирования
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

logger = logging.getLogger(__name__)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Главный обработчик всех текстовых сообщений"""
    user_id = update.effective_user.id
    text = update.message.text

    logger.debug("Received a text message")
    
    is_teacher = db.is_admin(user_id)
    
    # Проверяем, находится ли пользователь в режиме ответа на домашнее задание
    if context.user_data.get("homework_answer_state") == "waiting_files":
        await handle_homework_answer(update, context)
        return
    
    # Обработка специальных кнопок
    if text == "👨‍🏫 Режим учителя (вкл/выкл)" and is_teacher:
        await update.message.reply_text(
            "👨‍🏫 Режим учителя активирован",
            reply_markup=get_teacher_main_keyboard()
        )
        context.user_data["teacher_mode"] = True
        context.user_data["teacher_state"] = "main"
        return
    
    # Маршрутизация в зависимости от режима пользователя
    if context.user_data.get("teacher_mode"):
        # Режим учителя
        await teacher.handle_teacher_message(update, context)
    else:
        # Режим ученика
        await student.handle_student_message(update, context)


async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка загруженных документов (файлов)"""
    logger.info("Received a document")
    
    # Проверяем, не в процессе ли создания карточки (ожидание фото)
    if context.user_data.get("awaiting_quiz_photo"):
        from bot.handlers.teacher_quiz_creator import add_photo
        await add_photo(update, context)
        return
    
    # Проверяем режим пользователя
    if context.user_data.get("teacher_mode"):
        # Учитель загружает файл
        state = context.user_data.get("teacher_state")
        
        if state == "waiting_file":
            from bot.handlers.teacher import handle_file_upload
            await handle_file_upload(update, context)
        elif state == "waiting_homework_files":
            homework_id = context.user_data.get("current_homework_id")
            if homework_id:
                from bot.handlers.teacher import handle_homework_file_upload
                await handle_homework_file_upload(update, context, homework_id)
            else:
                await update.message.reply_text("❌ Ошибка: не выбрано домашнее задание")
        else:
            await update.message.reply_text(
                "Используйте кнопки меню для загрузки файлов",
                reply_markup=get_teacher_main_keyboard()
            )
    else:
        # Ученик отправляет файл (например, ответ на ДЗ)
        if context.user_data.get("homework_answer_state") == "waiting_files":
            await handle_homework_answer(update, context)
        else:
            await update.message.reply_text(
                "Чтобы отправить файл, используйте соответствующие команды в разделе ДЗ"
            )


async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка фотографий"""
    logger.info("Received a photo")
    await handle_document(update, context)


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Глобальный обработчик ошибок"""
    error = context.error
    logger.error(
        "Unhandled Telegram update error",
        exc_info=(type(error), error, error.__traceback__),
    )
    
    if update and update.effective_message:
        await update.effective_message.reply_text(
            "❌ Произошла внутренняя ошибка. Пожалуйста, попробуйте позже."
        )


def main():
    """Главная функция запуска бота"""
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN is not configured. Copy .env.example to .env and add a fresh token.")

    print("=" * 50)
    print("🤖 Бот для подготовки к ЕГЭ/ОГЭ по математике")
    print("=" * 50)
    print(f"📁 Файлы сохраняются в: {UPLOADS_DIR}")
    print("=" * 50)
    
    app = Application.builder().token(BOT_TOKEN).build()
    
    app.add_error_handler(error_handler)
    
    # === КОМАНДЫ ===
    app.add_handler(CommandHandler("start", start.start_command))
    app.add_handler(CommandHandler("help", start.start_command))
    
    # === ДИАЛОГ СОЗДАНИЯ КАРТОЧЕК (УЧИТЕЛЬ) ===
    quiz_creator_handler = ConversationHandler(
        entry_points=[
            MessageHandler(filters.Regex('^📝 Создать карточки$'), quiz_create_start)
        ],
        states={
            SELECT_SECTION: [MessageHandler(filters.TEXT & ~filters.COMMAND, select_section)],
            SELECT_TOPIC: [MessageHandler(filters.TEXT & ~filters.COMMAND, select_topic)],
            INPUT_QUESTION: [MessageHandler(filters.TEXT & ~filters.COMMAND, input_question)],
            ADD_PHOTO: [MessageHandler(filters.PHOTO | filters.TEXT, add_photo)],
            SELECT_ANSWER: [CallbackQueryHandler(handle_bank_callback, pattern="^bank_")],
            INPUT_CUSTOM_ANSWER: [MessageHandler(filters.TEXT & ~filters.COMMAND, input_custom_answer)],
            CONFIRM: [CallbackQueryHandler(handle_save_callback, pattern="^save_")],
        },
        fallbacks=[
            CommandHandler("cancel", cancel),
            MessageHandler(filters.Regex('^« Назад$|^Назад$'), cancel)
        ],
        name="quiz_creation",
        persistent=False
    )
    app.add_handler(quiz_creator_handler)
    
    # === CALLBACK-ЗАПРОСЫ (ИНЛАЙН КНОПКИ) ===
    # Используем ТОЛЬКО общий обработчик, который сам маршрутизирует
    app.add_handler(CallbackQueryHandler(handle_callback))
    
    # === ТЕКСТОВЫЕ СООБЩЕНИЯ ===
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # === ФАЙЛЫ И ФОТО ===
    app.add_handler(MessageHandler(filters.Document.ALL, handle_document))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    
    print("✅ Бот успешно запущен и готов к работе!")
    print("⚡ Нажмите Ctrl+C для остановки")
    print("=" * 50)
    
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
