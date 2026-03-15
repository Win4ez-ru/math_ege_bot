"""
Обработка создания домашних заданий
"""

from telegram import Update, KeyboardButton, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database.db_manager import db
from bot.keyboards import (
    get_teacher_main_keyboard, get_sections_keyboard,
    get_back_keyboard, get_topics_keyboard
)
from config.settings import UPLOADS_DIR
import os
from datetime import datetime


async def start_homework_creation(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Начать создание домашнего задания"""
    students = db.get_students()
    
    if not students:
        await update.message.reply_text(
            "👥 Пока нет учеников. Сначала ученики должны запустить бота.",
            reply_markup=get_teacher_main_keyboard()
        )
        return
    
    keyboard = []
    for student in students:
        name = student.get('note', student['first_name'])
        keyboard.append([KeyboardButton(f"👤 {name}")])
    
    keyboard.append([KeyboardButton("✅ Готово"), KeyboardButton("« Назад")])
    
    await update.message.reply_text(
        "📋 **Создание домашнего задания**\n\n"
        "Выберите учеников, которым хотите задать ДЗ.\n"
        "Нажимайте на имена, чтобы выбрать. Когда закончите, нажмите '✅ Готово'.",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    
    context.user_data["homework_data"] = {
        "student_ids": [],
        "students": students
    }
    context.user_data["teacher_state"] = "choosing_students_simple"


async def handle_simple_student_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Выбор учеников для ДЗ"""
    text = update.message.text
    homework_data = context.user_data.get("homework_data", {})
    students = homework_data.get("students", [])
    selected_ids = homework_data.get("student_ids", [])
    
    if text == "✅ Готово":
        if not selected_ids:
            await update.message.reply_text(
                "❌ Вы не выбрали ни одного ученика",
                reply_markup=get_teacher_main_keyboard()
            )
            context.user_data.pop("homework_data", None)
            context.user_data["teacher_state"] = "main"
            return
        
        await update.message.reply_text(
            f"✅ Выбрано учеников: {len(selected_ids)}\n\n"
            f"Теперь выберите раздел математики:",
            reply_markup=get_sections_keyboard()
        )
        context.user_data["teacher_state"] = "choosing_section_for_homework"
        return
    
    if text == "« Назад":
        await update.message.reply_text(
            "Панель учителя",
            reply_markup=get_teacher_main_keyboard()
        )
        context.user_data.pop("homework_data", None)
        context.user_data["teacher_state"] = "main"
        return
    
    for student in students:
        if student.get('note', student['first_name']) in text:
            student_id = student['id']
            if student_id in selected_ids:
                selected_ids.remove(student_id)
                await update.message.reply_text(f"❌ {student.get('note', student['first_name'])} убран")
            else:
                selected_ids.append(student_id)
                await update.message.reply_text(f"✅ {student.get('note', student['first_name'])} добавлен")
            
            homework_data["student_ids"] = selected_ids
            return
    
    await update.message.reply_text("Неверный выбор")


async def handle_section_for_homework(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Выбор раздела для ДЗ"""
    text = update.message.text
    sections = db.get_sections()
    
    if text == "« Назад":
        await start_homework_creation(update, context)
        return
    
    for section in sections:
        if section['icon'] in text:
            context.user_data["homework_data"]["section"] = section
            await update.message.reply_text(
                f"✅ Выбран раздел: {section['icon']} {section['name']}\n\n"
                f"Теперь введите **название** домашнего задания:",
                parse_mode="Markdown",
                reply_markup=get_back_keyboard()
            )
            context.user_data["teacher_state"] = "waiting_homework_title"
            return
    
    await update.message.reply_text(
        "Раздел не найден. Попробуйте еще раз:",
        reply_markup=get_sections_keyboard()
    )


async def handle_homework_title(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ввод названия ДЗ"""
    context.user_data["homework_data"]["title"] = update.message.text
    
    await update.message.reply_text(
        "Теперь введите **описание** задания (или нажмите 'Пропустить'):",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardMarkup([
            [KeyboardButton("⏭️ Пропустить описание")],
            [KeyboardButton("« Назад")]
        ], resize_keyboard=True)
    )
    context.user_data["teacher_state"] = "waiting_homework_description"


async def handle_homework_description(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ввод описания ДЗ"""
    text = update.message.text
    homework_data = context.user_data.get("homework_data", {})
    
    if text == "⏭️ Пропустить описание":
        homework_data["description"] = ""
        await create_homework_and_ask_files(update, context, homework_data)
    
    elif text == "« Назад":
        await update.message.reply_text(
            "Введите название домашнего задания:",
            reply_markup=get_back_keyboard()
        )
        context.user_data["teacher_state"] = "waiting_homework_title"
        return
    
    else:
        homework_data["description"] = text
        await create_homework_and_ask_files(update, context, homework_data)


async def create_homework_and_ask_files(update: Update, context: ContextTypes.DEFAULT_TYPE, homework_data):
    """Создать ДЗ и предложить загрузить файлы"""
    section = homework_data.get("section", {})
    title = homework_data.get("title")
    description = homework_data.get("description", "")
    
    homework_id = db.create_homework({
        "title": title,
        "description": description,
        "section_id": section.get("id"),
        "section_name": section.get("name"),
        "student_ids": homework_data.get("student_ids", []),
        "created_by": update.effective_user.id,
        "teacher_name": update.effective_user.first_name
    })
    
    context.user_data["current_homework_id"] = homework_id
    context.user_data["homework_data"]["id"] = homework_id
    
    message = (
        f"✅ Домашнее задание создано!\n\n"
        f"📌 Название: {title}\n"
        f"📚 Раздел: {section.get('name')}\n"
    )
    
    if description:
        message += f"\n📝 Описание: {description}\n"
    
    message += (
        f"\nТеперь вы можете загрузить файлы к заданию "
        f"(PDF, изображения, документы).\n"
        f"Когда закончите, нажмите '✅ Завершить'."
    )
    
    await update.message.reply_text(
        message,
        reply_markup=ReplyKeyboardMarkup([
            [KeyboardButton("✅ Завершить")],
            [KeyboardButton("« Назад")]
        ], resize_keyboard=True)
    )
    context.user_data["teacher_state"] = "waiting_homework_files"


async def handle_homework_files(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Загрузка файлов к домашнему заданию"""
    text = update.message.text
    homework_id = context.user_data.get("current_homework_id")
    homework_data = context.user_data.get("homework_data", {})
    
    if text == "✅ Завершить":
        await finalize_homework(update, context, homework_id, homework_data)
        return
    
    if text == "« Назад":
        await update.message.reply_text(
            "Введите описание задания (или нажмите 'Пропустить'):",
            reply_markup=ReplyKeyboardMarkup([
                [KeyboardButton("⏭️ Пропустить описание")],
                [KeyboardButton("« Назад")]
            ], resize_keyboard=True)
        )
        context.user_data["teacher_state"] = "waiting_homework_description"
        return
    
    await update.message.reply_text(
        "Отправьте файл или нажмите '✅ Завершить'"
    )


async def handle_homework_file_upload(update: Update, context: ContextTypes.DEFAULT_TYPE, homework_id):
    """Загрузка файла для домашнего задания"""
    homework = db.get_homework_by_id(homework_id)
    if not homework:
        await update.message.reply_text("Ошибка: задание не найдено")
        return
    
    file_data = {}
    if update.message.document:
        document = update.message.document
        file_data = {
            "type": "document",
            "file_id": document.file_id,
            "file_name": document.file_name,
            "file_size": document.file_size
        }
        file = document
    elif update.message.photo:
        photo = update.message.photo[-1]
        file_data = {
            "type": "photo",
            "file_id": photo.file_id,
            "file_name": f"photo_{datetime.now().timestamp()}.jpg",
            "file_size": photo.file_size
        }
        file = photo
    else:
        return
    
    try:
        file_obj = await context.bot.get_file(file.file_id)
        section_folder = UPLOADS_DIR / "homework" / homework_id
        section_folder.mkdir(parents=True, exist_ok=True)
        
        file_path = section_folder / file_data.get("file_name", f"file_{datetime.now().timestamp()}")
        await file_obj.download_to_drive(file_path)
        
        file_data["file_path"] = str(file_path)
        
        db.add_homework_file(homework_id, file_data)
        
        await update.message.reply_text(
            f"✅ Файл '{file_data.get('file_name', 'Файл')}' добавлен к заданию.\n"
            f"Можете добавить еще файлы или нажать '✅ Завершить'."
        )
    except Exception as e:
        print(f"Ошибка при загрузке файла для ДЗ: {e}")
        await update.message.reply_text("❌ Ошибка при загрузке файла")


async def finalize_homework(update: Update, context: ContextTypes.DEFAULT_TYPE, homework_id, homework_data):
    """Завершить создание ДЗ и отправить уведомления"""
    homework = db.get_homework_by_id(homework_id)
    
    if not homework:
        await update.message.reply_text("Ошибка: задание не найдено")
        return
    
    section = homework_data.get("section", {})
    student_ids = homework_data.get("student_ids", [])
    title = homework_data.get("title")
    description = homework_data.get("description", "")
    files = homework.get("files", [])
    
    students = db.get_students()
    student_names = []
    for student in students:
        if student['id'] in student_ids:
            student_names.append(student.get('note', student['first_name']))
    
    result_message = (
        f"✅ Домашнее задание создано!\n\n"
        f"📌 Название: {title}\n"
        f"📚 Раздел: {section.get('name')}\n"
    )
    
    if description:
        result_message += f"\n📝 Описание:\n{description}\n"
    
    if files:
        result_message += f"\n📎 Файлов прикреплено: {len(files)}\n"
    
    result_message += f"\n👥 Ученики ({len(student_ids)}):\n"
    for name in student_names:
        result_message += f"• {name}\n"
    
    await update.message.reply_text(
        result_message,
        reply_markup=get_teacher_main_keyboard()
    )
    
    for student_id in student_ids:
        try:
            reply_button = InlineKeyboardButton(
                "📤 Отправить ответ", 
                callback_data=f"answer_hw_{homework_id}"
            )
            reply_markup = InlineKeyboardMarkup([[reply_button]])
            
            notification = (
                f"📋 Новое домашнее задание!\n\n"
                f"📌 {title}\n"
                f"📚 Раздел: {section.get('name')}\n"
            )
            
            if description:
                notification += f"\n📝 {description}\n"
            
            if files:
                notification += f"\n📎 К заданию прикреплено {len(files)} файлов\n"
            
            notification += f"\n👨‍🏫 От учителя: {update.effective_user.first_name}"
            
            await context.bot.send_message(
                chat_id=student_id,
                text=notification,
                reply_markup=reply_markup
            )
            
            for file in files:
                try:
                    if file.get("type") == "document":
                        await context.bot.send_document(
                            chat_id=student_id,
                            document=file["file_id"],
                            caption=f"📎 Файл к заданию '{title}'"
                        )
                    elif file.get("type") == "photo":
                        await context.bot.send_photo(
                            chat_id=student_id,
                            photo=file["file_id"],
                            caption=f"📎 Фото к заданию '{title}'"
                        )
                except Exception as e:
                    print(f"Не удалось отправить файл ученику {student_id}: {e}")
                    
        except Exception as e:
            print(f"Не удалось отправить уведомление ученику {student_id}: {e}")
    
    context.user_data.pop("homework_data", None)
    context.user_data.pop("current_homework_id", None)
    context.user_data["teacher_state"] = "main"


async def handle_topic_for_homework(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Выбор темы для ДЗ"""
    text = update.message.text
    homework_data = context.user_data.get("homework_data", {})
    section = homework_data.get("section")
    
    if not section:
        return
    
    if text == "⏭️ Пропустить (без темы)":
        homework_data["topic"] = None
        await update.message.reply_text(
            "Введите название домашнего задания:",
            reply_markup=get_back_keyboard()
        )
        context.user_data["teacher_state"] = "waiting_homework_title"
        return
    
    if text == "« Назад":
        await update.message.reply_text(
            "Выберите раздел:",
            reply_markup=get_sections_keyboard()
        )
        context.user_data["teacher_state"] = "choosing_section_for_homework"
        return
    
    topics = db.get_topics_by_section(section['id'])
    for topic in topics:
        if topic['name'] in text:
            homework_data["topic"] = topic
            await update.message.reply_text(
                f"✅ Выбрана тема: {topic['name']}\n\n"
                f"Введите название домашнего задания:",
                reply_markup=get_back_keyboard()
            )
            context.user_data["teacher_state"] = "waiting_homework_title"
            return
    
    await update.message.reply_text(
        "Тема не найдена. Попробуйте еще раз:",
        reply_markup=get_topics_keyboard(section['id'])
    )