#!/usr/bin/env python3
import logging
import re
from telegram import Update
from telegram.ext import (
    Application, CommandHandler, MessageHandler,
    filters, ContextTypes, CallbackQueryHandler
)

from config.settings import BOT_TOKEN, ADMIN_ID, UPLOADS_DIR
from bot.keyboards import get_main_keyboard, get_teacher_main_keyboard
from bot.handlers import start, student, teacher
from bot.handlers.callback_handler import handle_callback
from bot.handlers.homework_answers import (
    handle_homework_answer_command,
    handle_homework_answer
)
from database.db_manager import db

# Настройка логирования
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Главный обработчик сообщений"""
    user_id = update.effective_user.id
    text = update.message.text
    
    print(f"📨 Получено: '{text}' от {user_id}")
    
    is_teacher = db.is_admin(user_id)
    
    # Проверяем, находится ли пользователь в режиме ответа на ДЗ
    if context.user_data.get("homework_answer_state") == "waiting_files":
        await handle_homework_answer(update, context)
        return
    
    # Специальные кнопки
    if text == "👨‍🏫 Режим учителя (вкл/выкл)" and is_teacher:
        print("🔘 Нажата кнопка режима учителя")
        await update.message.reply_text(
            "👨‍🏫 Режим учителя активен",
            reply_markup=get_teacher_main_keyboard()
        )
        context.user_data["teacher_mode"] = True
        context.user_data["teacher_state"] = "main"
        return
    
    # Если пользователь в режиме учителя
    if context.user_data.get("teacher_mode"):
        print(f"👨‍🏫 Режим учителя, состояние: {context.user_data.get('teacher_state', 'main')}")
        await teacher.handle_teacher_message(update, context)
    else:
        # Режим ученика
        print(f"👨‍🎓 Режим ученика, состояние: {context.user_data.get('student_state', 'main')}")
        await student.handle_student_message(update, context)

async def handle_document(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка документов (файлов)"""
    user_id = update.effective_user.id
    is_teacher = db.is_admin(user_id)
    
    print(f"📎 Получен файл от {user_id}")
    
    # Проверяем, в каком режиме загружается файл
    if context.user_data.get("teacher_mode"):
        # В режиме учителя - загрузка материала или файлов к ДЗ
        state = context.user_data.get("teacher_state")
        
        if state == "waiting_file":
            # Загрузка материала
            await teacher.handle_file_upload(update, context)
        elif state == "waiting_homework_files":
            # Загрузка файла к домашнему заданию
            homework_id = context.user_data.get("current_homework_id")
            if homework_id:
                await teacher.handle_homework_file_upload(update, context, homework_id)
            else:
                await update.message.reply_text("Ошибка: не выбрано домашнее задание")
        else:
            await update.message.reply_text("Используйте кнопки меню для загрузки файлов")
    else:
        # В режиме ученика - проверяем, не отвечает ли он на ДЗ
        if context.user_data.get("homework_answer_state") == "waiting_files":
            await handle_homework_answer(update, context)
        else:
            await update.message.reply_text("Чтобы отправить файл, используйте соответствующие команды")

async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка фотографий"""
    user_id = update.effective_user.id
    
    print(f"📸 Получено фото от {user_id}")
    
    # Фото обрабатываем так же как документы
    await handle_document(update, context)

def main():
    """Запуск бота"""
    print("🤖 Бот для подготовки к ЕГЭ/ОГЭ по математике запущен...")
    print(f"👨‍🏫 Режим учителя доступен для ID: {ADMIN_ID}")
    print(f"📁 Файлы сохраняются в: {UPLOADS_DIR}")
    
    app = Application.builder().token(BOT_TOKEN).build()
    
    # Команды
    app.add_handler(CommandHandler("start", start.start_command))
    
    # Callback запросы (инлайн кнопки)
    app.add_handler(CallbackQueryHandler(handle_callback))
    
    # Текстовые сообщения (все, кроме команд)
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    
    # Документы (файлы)
    app.add_handler(MessageHandler(filters.Document.ALL, handle_document))
    
    # Фотографии
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))
    
    print("✅ Бот успешно запущен и готов к работе!")
    print("⚡ Нажми Ctrl+C для остановки")
    
    app.run_polling()

if __name__ == "__main__":
    main()