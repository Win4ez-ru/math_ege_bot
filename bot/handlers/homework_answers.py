from telegram import Update, KeyboardButton, ReplyKeyboardMarkup
from telegram.ext import ContextTypes
from database.db_manager import db
from bot.keyboards import get_main_keyboard, get_back_keyboard
from config.settings import UPLOADS_DIR
from datetime import datetime
import os

async def handle_homework_answer_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка команды /answer_homework_id"""
    text = update.message.text
    user_id = update.effective_user.id
    
    if not text.startswith("/answer_"):
        return
    
    homework_id = text.replace("/answer_", "")
    homework = db.get_homework_by_id(homework_id)
    
    if not homework:
        await update.message.reply_text("❌ Задание не найдено")
        return
    
    if user_id not in homework.get("student_ids", []):
        await update.message.reply_text("❌ Это задание не для вас")
        return
    
    context.user_data["current_homework"] = homework
    context.user_data["homework_answer_state"] = "waiting_files"
    
    await update.message.reply_text(
        f"📋 **Отправка ответа на задание**\n\n"
        f"📌 **{homework.get('title')}**\n"
        f"📚 Раздел: {homework.get('section_name')}\n\n"
        f"Отправьте файлы с решением (можно несколько).\n"
        f"Когда закончите, нажмите '✅ Отправить'.",
        
        reply_markup=ReplyKeyboardMarkup([
            [KeyboardButton("✅ Отправить")],
            [KeyboardButton("« Отмена")]
        ], resize_keyboard=True)
    )

async def handle_homework_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка отправки ответа на ДЗ"""
    text = update.message.text
    user_id = update.effective_user.id
    homework = context.user_data.get("current_homework")
    
    if not homework:
        return
    
    if text == "« Отмена":
        context.user_data.pop("current_homework", None)
        context.user_data.pop("homework_answer_state", None)
        context.user_data.pop("answer_files", None)
        is_teacher = db.is_admin(user_id)
        await update.message.reply_text(
            "Отправка ответа отменена",
            reply_markup=get_main_keyboard(is_teacher=is_teacher)
        )
        return
    
    if text == "✅ Отправить":
        # Завершаем отправку
        await finalize_answer(update, context, homework)
        return
    
    # Если это файл
    if update.message.document or update.message.photo:
        await handle_answer_file_upload(update, context, homework)
        return
    
    await update.message.reply_text(
        "Отправьте файл с решением или нажмите '✅ Отправить'"
    )

async def handle_answer_file_upload(update: Update, context: ContextTypes.DEFAULT_TYPE, homework):
    """Загрузка файла с ответом"""
    user_id = update.effective_user.id
    homework_id = homework.get("id")
    
    # Определяем тип файла
    answer_data = {
        "submitted_at": datetime.now().isoformat()
    }
    
    if update.message.document:
        document = update.message.document
        answer_data.update({
            "type": "document",
            "file_id": document.file_id,
            "file_name": document.file_name,
            "file_size": document.file_size
        })
        file = document
        file_type = "документ"
    elif update.message.photo:
        photo = update.message.photo[-1]
        answer_data.update({
            "type": "photo",
            "file_id": photo.file_id,
            "file_name": f"answer_{datetime.now().timestamp()}.jpg",
            "file_size": photo.file_size
        })
        file = photo
        file_type = "фото"
    else:
        return
    
    # Сохраняем файл локально
    try:
        file_obj = await context.bot.get_file(file.file_id)
        answers_folder = UPLOADS_DIR / "homework_answers" / homework_id / str(user_id)
        answers_folder.mkdir(parents=True, exist_ok=True)
        
        file_path = answers_folder / answer_data.get("file_name", f"answer_{datetime.now().timestamp()}")
        await file_obj.download_to_drive(file_path)
        
        answer_data["file_path"] = str(file_path)
        
        # Сохраняем в БД
        db.submit_homework_answer(homework_id, user_id, answer_data)
        
        if "answer_files" not in context.user_data:
            context.user_data["answer_files"] = []
        context.user_data["answer_files"].append(answer_data)
        
        await update.message.reply_text(
            f"✅ {file_type} '{answer_data.get('file_name', 'Файл')}' добавлен к ответу.\n"
            f"Можете добавить еще файлы или нажать '✅ Отправить'."
        )
    except Exception as e:
        print(f"Ошибка при загрузке ответа: {e}")
        await update.message.reply_text("❌ Ошибка при загрузке файла")

async def finalize_answer(update: Update, context: ContextTypes.DEFAULT_TYPE, homework):
    """Завершить отправку ответа"""
    user_id = update.effective_user.id
    homework_id = homework.get("id")
    answer_files = context.user_data.get("answer_files", [])
    
    # Получаем учителя, который создал задание
    teacher_id = homework.get("created_by")
    
    # Получаем информацию об ученике
    student = db.get_student(user_id)
    student_name = student.get('note', update.effective_user.first_name) if student else update.effective_user.first_name
    
    # Отправляем уведомление учителю
    try:
        notification = (
            f"📬 Получен ответ на домашнее задание!\n\n"
            f"👤 Ученик: {student_name}\n"
            f"📌 Задание: {homework.get('title')}\n"
            f"📚 Раздел: {homework.get('section_name')}\n"
            f"📎 Файлов в ответе: {len(answer_files)}"
        )
        
        await context.bot.send_message(
            chat_id=teacher_id,
            text=notification
        )
        
        # Отправляем файлы учителю (каждый отдельным сообщением)
        for file in answer_files:
            try:
                if file.get("type") == "document":
                    await context.bot.send_document(
                        chat_id=teacher_id,
                        document=file["file_id"],
                        caption=f"📎 Ответ от {student_name} на задание '{homework.get('title')}'"
                    )
                elif file.get("type") == "photo":
                    await context.bot.send_photo(
                        chat_id=teacher_id,
                        photo=file["file_id"],
                        caption=f"📎 Ответ от {student_name} на задание '{homework.get('title')}'"
                    )
            except Exception as e:
                print(f"Не удалось отправить файл учителю: {e}")
                
    except Exception as e:
        print(f"Не удалось уведомить учителя: {e}")
    
    await update.message.reply_text(
        f"✅ Ответ отправлен!\n\n"
        f"Ваш ответ на задание '{homework.get('title')}' отправлен учителю.",
        reply_markup=get_main_keyboard(is_teacher=False)
    )
    
    # Очищаем данные
    context.user_data.pop("current_homework", None)
    context.user_data.pop("homework_answer_state", None)
    context.user_data.pop("answer_files", None)