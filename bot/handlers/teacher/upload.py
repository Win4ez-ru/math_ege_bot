"""
Обработка загрузки материалов (файлы, ссылки, видео)
"""

from telegram import Update, KeyboardButton, ReplyKeyboardMarkup
from telegram.ext import ContextTypes
from database.db_manager import db
from bot.keyboards import (
    get_teacher_main_keyboard, get_teacher_categories_keyboard,
    get_sections_keyboard, get_back_keyboard
)
from config.settings import UPLOADS_DIR
import os
from datetime import datetime


async def handle_section_for_upload(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Выбор раздела для загрузки материала"""
    text = update.message.text
    sections = db.get_sections()
    
    if text == "« Назад":
        await update.message.reply_text(
            "Панель учителя",
            reply_markup=get_teacher_main_keyboard()
        )
        context.user_data["teacher_state"] = "main"
        return
    
    for section in sections:
        if section['icon'] in text:
            context.user_data["current_section"] = section
            await update.message.reply_text(
                f"✅ Выбран раздел: {section['icon']} {section['name']}\n\n"
                f"Теперь выберите категорию материала:",
                reply_markup=get_teacher_categories_keyboard()
            )
            context.user_data["teacher_state"] = "choosing_category"
            return
    
    await update.message.reply_text(
        "Раздел не найден. Попробуйте еще раз:",
        reply_markup=get_sections_keyboard()
    )


async def handle_category_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка выбора категории для загрузки"""
    text = update.message.text
    section = context.user_data.get("current_section")
    upload_type = context.user_data.get("upload_type", "file")
    
    if not section:
        await update.message.reply_text(
            "Ошибка: раздел не выбран",
            reply_markup=get_teacher_main_keyboard()
        )
        context.user_data["teacher_state"] = "main"
        return
    
    if text == "« Назад":
        await update.message.reply_text(
            "Выберите раздел математики:",
            reply_markup=get_sections_keyboard()
        )
        context.user_data["teacher_state"] = "choosing_section_for_upload"
        return
    
    # Определяем категорию по тексту кнопки
    categories = [
        {"id": "theory", "name": "Теория по темам", "btn": "Теория по темам"},
        {"id": "tasks", "name": "Сборники задач", "btn": "Сборники задач"},
        {"id": "quiz_cards", "name": "Карточки с задачами", "btn": "Карточки с задачами"},
        {"id": "videos", "name": "Видео-разборы", "btn": "Видео-разборы"},
        {"id": "useful_files", "name": "Полезные файлы", "btn": "Полезные файлы"},
    ]
    
    selected_category = None
    for cat in categories:
        if cat["btn"] == text:
            selected_category = cat
            break
    
    if not selected_category:
        await update.message.reply_text(
            "Категория не найдена. Попробуйте еще раз:",
            reply_markup=get_teacher_categories_keyboard()
        )
        return
    
    # Сохраняем данные загрузки
    context.user_data["upload_data"] = {
        "section_id": section["id"],
        "section_name": section["name"],
        "category": selected_category["id"],
        "category_name": selected_category["name"],
        "type": upload_type
    }
    
    # Для "Полезные файлы" - не спрашиваем тему
    if selected_category["id"] == "useful_files":
        await proceed_with_upload(update, context, context.user_data["upload_data"])
        return
    
    # Для остальных - спрашиваем тему
    from bot.keyboards import get_topics_keyboard
    topics = db.get_topics_by_section(section["id"])
    
    if not topics:
        # Если нет тем, можно загружать без темы
        await update.message.reply_text(
            f"⚠️ В этом разделе пока нет тем.\n"
            f"Хотите загрузить материал без темы?",
            reply_markup=ReplyKeyboardMarkup([
                [KeyboardButton("✅ Загрузить без темы")],
                [KeyboardButton("« Назад")]
            ], resize_keyboard=True)
        )
        context.user_data["teacher_state"] = "confirm_upload_without_topic"
        return
    
    # Создаем клавиатуру с темами
    keyboard = []
    row = []
    for topic in topics:
        btn_text = f"{topic.get('icon', '📌')} {topic['name']}"
        row.append(KeyboardButton(btn_text))
        if len(row) == 2:
            keyboard.append(row)
            row = []
    if row:
        keyboard.append(row)
    
    keyboard.append([KeyboardButton("⏭️ Загрузить без темы")])
    keyboard.append([KeyboardButton("« Назад")])
    
    await update.message.reply_text(
        f"📤 **Загрузка материала**\n\n"
        f"Раздел: {section['name']}\n"
        f"Категория: {selected_category['name']}\n\n"
        f"Выберите тему:",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    context.user_data["teacher_state"] = "choosing_topic_for_upload"


async def handle_topic_for_upload(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка выбора темы для загрузки"""
    text = update.message.text
    upload_data = context.user_data.get("upload_data", {})
    section = context.user_data.get("current_section")
    
    if not section or not upload_data:
        return
    
    if text == "« Назад":
        await update.message.reply_text(
            "Выберите категорию:",
            reply_markup=get_teacher_categories_keyboard()
        )
        context.user_data["teacher_state"] = "choosing_category"
        return
    
    if text == "⏭️ Загрузить без темы":
        upload_data["topic_id"] = None
        upload_data["topic_name"] = None
        await proceed_with_upload(update, context, upload_data)
        return
    
    # Ищем выбранную тему
    topics = db.get_topics_by_section(section["id"])
    selected_topic = None
    
    for topic in topics:
        # Сравниваем по названию (оно теперь единое)
        if topic['name'] == text or topic['name'] in text:
            selected_topic = topic
            break
    
    if not selected_topic:
        await update.message.reply_text(
            "Тема не найдена. Попробуйте еще раз:",
            reply_markup=get_topics_keyboard(section["id"])
        )
        return
    
    # Сохраняем и ID, и название
    upload_data["topic_id"] = selected_topic["id"]
    upload_data["topic_name"] = selected_topic["name"]  # Сохраняем полное название
    
    await proceed_with_upload(update, context, upload_data)


async def proceed_with_upload(update: Update, context: ContextTypes.DEFAULT_TYPE, upload_data):
    """Продолжить загрузку после выбора темы"""
    upload_type = upload_data.get("type")
    
    topic_text = f"Тема: {upload_data.get('topic_name', 'Без темы')}"
    
    if upload_type == "file":
        await update.message.reply_text(
            f"📤 **Загрузка файла**\n\n"
            f"Раздел: {upload_data.get('section_name')}\n"
            f"Категория: {upload_data.get('category_name')}\n"
            f"{topic_text}\n\n"
            f"Отправьте файл:",
            parse_mode="Markdown",
            reply_markup=get_back_keyboard()
        )
        context.user_data["teacher_state"] = "waiting_file"
    
    elif upload_type == "link":
        await update.message.reply_text(
            f"🔗 **Добавление ссылки**\n\n"
            f"Раздел: {upload_data.get('section_name')}\n"
            f"Категория: {upload_data.get('category_name')}\n"
            f"{topic_text}\n\n"
            f"Отправьте ссылку:",
            parse_mode="Markdown",
            reply_markup=get_back_keyboard()
        )
        context.user_data["teacher_state"] = "waiting_link"


async def handle_file_upload(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка загруженного файла"""
    if not update.message.document:
        await update.message.reply_text(
            "Пожалуйста, отправьте файл",
            reply_markup=get_back_keyboard()
        )
        return
    
    document = update.message.document
    upload_data = context.user_data.get("upload_data", {})
    
    if not upload_data:
        await update.message.reply_text(
            "Ошибка: данные загрузки не найдены",
            reply_markup=get_teacher_main_keyboard()
        )
        context.user_data["teacher_state"] = "main"
        return
    
    print(f"📁 Загружается файл: {document.file_name}")
    print(f"📊 Данные загрузки: {upload_data}")
    
    try:
        file = await context.bot.get_file(document.file_id)
        
        section_id = upload_data.get("section_id", "other")
        topic_id = upload_data.get("topic_id")
        category = upload_data.get("category", "other")
        
        section_folder = UPLOADS_DIR / section_id
        section_folder.mkdir(parents=True, exist_ok=True)
        
        if topic_id:
            topic_folder = section_folder / topic_id
            topic_folder.mkdir(parents=True, exist_ok=True)
            file_path = topic_folder / document.file_name
            save_path = file_path
        else:
            if category == "useful_files":
                useful_folder = section_folder / "useful_files"
                useful_folder.mkdir(parents=True, exist_ok=True)
                file_path = useful_folder / document.file_name
                save_path = file_path
            else:
                no_topic_folder = section_folder / "no_topic"
                no_topic_folder.mkdir(parents=True, exist_ok=True)
                file_path = no_topic_folder / document.file_name
                save_path = file_path
        
        await file.download_to_drive(save_path)
        
        material_data = {
            "title": document.file_name,
            "section_id": section_id,
            "section_name": upload_data.get("section_name"),
            "topic_id": topic_id,
            "topic_name": upload_data.get("topic_name"),
            "category": upload_data.get("category"),
            "category_name": upload_data.get("category_name"),
            "type": "file",
            "file_id": document.file_id,
            "file_path": str(save_path),
            "file_size": document.file_size,
            "uploaded_by": update.effective_user.id
        }
        
        material_id = db.add_material(material_data)
        print(f"✅ Материал сохранен с ID: {material_id}")
        
        topic_text = f"\nТема: {upload_data.get('topic_name', 'Без темы')}" 
        
        await update.message.reply_text(
            f"✅ Файл успешно загружен!\n\n"
            f"Название: {document.file_name}\n"
            f"Раздел: {upload_data.get('section_name')}\n"
            f"Категория: {upload_data.get('category_name')}{topic_text}\n"
            f"Размер: {document.file_size / 1024:.1f} КБ",
            reply_markup=get_teacher_main_keyboard()
        )
        
        context.user_data.pop("teacher_state", None)
        context.user_data.pop("upload_data", None)
        context.user_data.pop("upload_type", None)
        
    except Exception as e:
        print(f"Ошибка при загрузке файла: {e}")
        await update.message.reply_text(
            f"❌ Ошибка при загрузке файла: {str(e)}",
            reply_markup=get_back_keyboard()
        )


async def handle_link_upload(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка ссылки"""
    text = update.message.text
    upload_data = context.user_data.get("upload_data", {})
    
    if not upload_data:
        await update.message.reply_text(
            "Ошибка: данные загрузки не найдены",
            reply_markup=get_teacher_main_keyboard()
        )
        context.user_data["teacher_state"] = "main"
        return
    
    if not (text.startswith("http://") or text.startswith("https://")):
        await update.message.reply_text(
            "Пожалуйста, отправьте корректную ссылку (начинается с http:// или https://)",
            reply_markup=get_back_keyboard()
        )
        return
    
    material_data = {
        "title": f"Ссылка по разделу {upload_data.get('section_name', 'математике')}",
        "section_id": upload_data.get("section_id"),
        "section_name": upload_data.get("section_name"),
        "topic_id": upload_data.get("topic_id"),
        "topic_name": upload_data.get("topic_name"),
        "category": upload_data.get("category"),
        "type": "link",
        "url": text,
        "uploaded_by": update.effective_user.id
    }
    
    material_id = db.add_material(material_data)
    
    await update.message.reply_text(
        f"✅ Ссылка успешно сохранена!\n\n"
        f"Раздел: {upload_data.get('section_name')}\n"
        f"Категория: {upload_data.get('category_name')}\n"
        f"Тема: {upload_data.get('topic_name', 'Без темы')}",
        reply_markup=get_teacher_main_keyboard()
    )
    
    context.user_data.pop("teacher_state", None)
    context.user_data.pop("upload_data", None)
    context.user_data.pop("upload_type", None)


async def handle_video_upload(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка видео"""
    text = update.message.text
    upload_data = context.user_data.get("upload_data", {})
    
    if not upload_data:
        await update.message.reply_text(
            "Ошибка: данные загрузки не найдены",
            reply_markup=get_teacher_main_keyboard()
        )
        context.user_data["teacher_state"] = "main"
        return
    
    if not (text.startswith("http://") or text.startswith("https://")):
        await update.message.reply_text(
            "Пожалуйста, отправьте ссылку на видео",
            reply_markup=get_back_keyboard()
        )
        return
    
    material_data = {
        "title": f"Видео по разделу {upload_data.get('section_name', 'математике')}",
        "section_id": upload_data.get("section_id"),
        "section_name": upload_data.get("section_name"),
        "topic_id": upload_data.get("topic_id"),
        "topic_name": upload_data.get("topic_name"),
        "category": "videos",
        "type": "video",
        "url": text,
        "uploaded_by": update.effective_user.id
    }
    
    material_id = db.add_material(material_data)
    
    await update.message.reply_text(
        f"✅ Видео успешно добавлено!\n\n"
        f"Раздел: {upload_data.get('section_name')}\n"
        f"Тема: {upload_data.get('topic_name', 'Без темы')}",
        reply_markup=get_teacher_main_keyboard()
    )
    
    context.user_data.pop("teacher_state", None)
    context.user_data.pop("upload_data", None)
    context.user_data.pop("upload_type", None)