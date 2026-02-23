import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup
from telegram.ext import ContextTypes
from database.db_manager import db
from bot.keyboards import get_main_keyboard

async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка нажатий на инлайн кнопки"""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    
    if data.startswith("download_"):
        material_id = data.replace("download_", "")
        await handle_download(query, context, material_id)
    
    elif data.startswith("back_"):
        await handle_back(query, context)
    
    elif data.startswith("answer_hw_"):
        homework_id = data.replace("answer_hw_", "")
        await handle_homework_answer_callback(query, context, homework_id)
    
    elif data.startswith("view_hw_"):  # Новый обработчик для просмотра ДЗ
        homework_id = data.replace("view_hw_", "")
        await handle_view_homework_callback(query, context, homework_id)

async def handle_homework_answer_callback(query, context, homework_id):
    """Обработка нажатия на кнопку ответа на ДЗ"""
    user_id = query.from_user.id
    
    homework = db.get_homework_by_id(homework_id)
    
    if not homework:
        await query.message.reply_text("❌ Задание не найдено")
        return
    
    if user_id not in homework.get("student_ids", []):
        await query.message.reply_text("❌ Это задание не для вас")
        return
    
    context.user_data["current_homework"] = homework
    context.user_data["homework_answer_state"] = "waiting_files"
    
    await query.message.reply_text(
        f"📋 Отправка ответа на задание\n\n"
        f"📌 {homework.get('title')}\n"
        f"📚 Раздел: {homework.get('section_name')}\n\n"
        f"Отправьте файлы с решением (можно несколько).\n"
        f"Когда закончите, нажмите '✅ Отправить'.",
        reply_markup=ReplyKeyboardMarkup([
            [KeyboardButton("✅ Отправить")],
            [KeyboardButton("« Отмена")]
        ], resize_keyboard=True)
    )

async def handle_view_homework_callback(query, context, homework_id):
    """Просмотр проверенного ДЗ"""
    user_id = query.from_user.id
    
    homework = db.get_homework_by_id(homework_id)
    
    if not homework:
        await query.message.reply_text("❌ Задание не найдено")
        return
    
    # Получаем оценку
    grade_info = homework.get("graded", {}).get(str(user_id), {})
    
    message = (
        f"📌 **{homework.get('title')}**\n"
        f"📚 Раздел: {homework.get('section_name')}\n"
        f"⭐ **Оценка: {grade_info.get('grade', '?')}**\n"
    )
    
    if grade_info.get("comment"):
        message += f"📝 Комментарий: {grade_info.get('comment')}\n"
    
    await query.message.reply_text(
        message,
        parse_mode="Markdown"
    )
    
    # Показываем файлы ответа
    answers = db.get_student_submissions(homework_id, user_id)
    
    if answers:
        await query.message.reply_text("📎 **Ваши файлы ответа:**", parse_mode="Markdown")
        for answer in answers:
            try:
                if answer.get("type") == "document":
                    await query.message.reply_document(
                        document=answer["file_id"],
                        caption=f"📎 Ваш ответ"
                    )
                elif answer.get("type") == "photo":
                    await query.message.reply_photo(
                        photo=answer["file_id"],
                        caption=f"📎 Ваш ответ"
                    )
            except Exception as e:
                print(f"Ошибка при отправке файла: {e}")

async def handle_download(query, context, material_id):
    """Отправка файла пользователю (упрощенная версия)"""
    materials = db.data.get("materials", [])
    
    for material in materials:
        if material["id"] == material_id:
            db.increment_downloads(material_id)
            
            # Если есть file_id, используем его (самый надежный способ)
            if material.get("file_id"):
                try:
                    await query.message.reply_document(
                        document=material["file_id"],
                        caption=f"📥 {material['title']}"
                    )
                    return
                except Exception as e:
                    print(f"Ошибка при отправке по file_id: {e}")
                    # Если не получилось, пробуем отправить файл
                    pass
            
            # Если нет file_id или он не сработал, пробуем отправить файл
            if material.get("file_path"):
                file_path = material["file_path"]
                if os.path.exists(file_path):
                    try:
                        with open(file_path, 'rb') as f:
                            await query.message.reply_document(
                                document=f,
                                filename=material["title"],
                                caption=f"📥 {material['title']}"
                            )
                        return
                    except Exception as e:
                        print(f"Ошибка при отправке файла: {e}")
                        await query.message.reply_text("❌ Не удалось отправить файл")
                else:
                    await query.message.reply_text("❌ Файл не найден на сервере")
            
            # Если есть ссылка
            elif material.get("url"):
                await query.message.reply_text(
                    f"🔗 {material['title']}:\n{material['url']}"
                )
            
            return
    
    await query.message.reply_text("❌ Материал не найден")

async def handle_back(query, context):
    """Обработка возврата"""
    is_teacher = db.is_admin(query.from_user.id)
    await query.message.reply_text(
        "Главное меню",
        reply_markup=get_main_keyboard(is_teacher=is_teacher)
    )