"""
Обработка заполнения прогресса учеников
"""

from telegram import Update, KeyboardButton, ReplyKeyboardMarkup
from telegram.ext import ContextTypes
from database.db_manager import db
from bot.keyboards import (
    get_teacher_main_keyboard, get_sections_keyboard,
    get_back_keyboard, get_topics_keyboard
)


async def start_progress(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Начать заполнение прогресса"""
    students = db.get_students()
    
    if not students:
        await update.message.reply_text(
            "👥 Пока нет учеников",
            reply_markup=get_teacher_main_keyboard()
        )
        return
    
    keyboard = []
    for student in students:
        name = student.get('note', student['first_name'])
        keyboard.append([KeyboardButton(f"👤 {name}")])
    
    keyboard.append([KeyboardButton("« Назад")])
    
    await update.message.reply_text(
        "Выберите ученика:",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    context.user_data["teacher_state"] = "progress_student"


async def handle_progress_student(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Выбор ученика для прогресса"""
    text = update.message.text
    students = db.get_students()
    
    if text == "« Назад":
        await start_progress(update, context)
        return
    
    for student in students:
        if student.get('note', student['first_name']) in text:
            context.user_data["progress_data"] = {
                "student_id": student['id'],
                "student_name": student.get('note', student['first_name'])
            }
            await update.message.reply_text(
                "Выберите раздел математики:",
                reply_markup=get_sections_keyboard()
            )
            context.user_data["teacher_state"] = "progress_section"
            return
    
    await update.message.reply_text(
        "Ученик не найден",
        reply_markup=get_teacher_main_keyboard()
    )


async def handle_progress_section(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Выбор раздела для прогресса"""
    text = update.message.text
    sections = db.get_sections()
    
    if text == "« Назад":
        await start_progress(update, context)
        return
    
    for section in sections:
        if section['icon'] in text:
            context.user_data["progress_data"]["section"] = section
            
            topics = db.get_topics_by_section(section["id"])
            
            if not topics:
                await update.message.reply_text(
                    "Введите тему:",
                    reply_markup=get_back_keyboard()
                )
                context.user_data["teacher_state"] = "progress_topic"
                return
            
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
            
            keyboard.append([KeyboardButton("📝 Ввести свою тему")])
            keyboard.append([KeyboardButton("« Назад")])
            
            await update.message.reply_text(
                f"Выберите тему для раздела {section['name']}:",
                reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
            )
            context.user_data["teacher_state"] = "progress_topic"
            return
    
    await update.message.reply_text(
        "Раздел не найден",
        reply_markup=get_sections_keyboard()
    )


async def handle_progress_topic(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ввод темы для прогресса"""
    text = update.message.text
    
    if text == "« Назад":
        await handle_progress_section(update, context)
        return
    
    if text == "📝 Ввести свою тему":
        await update.message.reply_text(
            "Введите название темы:",
            reply_markup=get_back_keyboard()
        )
        context.user_data["teacher_state"] = "progress_custom_topic"
        return
    
    context.user_data["progress_data"]["topic"] = text
    
    keyboard = [
        [KeyboardButton("5"), KeyboardButton("4")],
        [KeyboardButton("3"), KeyboardButton("2")],
        [KeyboardButton("✅ Сохранить"), KeyboardButton("« Отмена")]
    ]
    
    await update.message.reply_text(
        "Введите оценку:",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    context.user_data["teacher_state"] = "progress_grade"


async def handle_progress_custom_topic(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ввод своей темы для прогресса"""
    text = update.message.text
    
    if text == "« Назад":
        await handle_progress_section(update, context)
        return
    
    context.user_data["progress_data"]["topic"] = text
    
    keyboard = [
        [KeyboardButton("5"), KeyboardButton("4")],
        [KeyboardButton("3"), KeyboardButton("2")],
        [KeyboardButton("✅ Сохранить"), KeyboardButton("« Отмена")]
    ]
    
    await update.message.reply_text(
        "Введите оценку:",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    context.user_data["teacher_state"] = "progress_grade"


async def handle_progress_grade(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ввод оценки и сохранение прогресса"""
    text = update.message.text
    
    if text == "✅ Сохранить":
        data = context.user_data.get("progress_data", {})
        
        if not data.get("grade"):
            await update.message.reply_text(
                "Сначала выберите оценку"
            )
            return
        
        db.add_progress(
            student_id=data.get("student_id"),
            section_id=data.get("section", {}).get("id"),
            topic=data.get("topic"),
            grade=data.get("grade", "5")
        )
        
        await update.message.reply_text(
            f"✅ Прогресс сохранен!\n\n"
            f"Ученик: {data.get('student_name')}\n"
            f"Раздел: {data.get('section', {}).get('name')}\n"
            f"Тема: {data.get('topic')}\n"
            f"Оценка: {data.get('grade')}",
            reply_markup=get_teacher_main_keyboard()
        )
        context.user_data.pop("progress_data", None)
        context.user_data["teacher_state"] = "main"
    
    elif text in ["5", "4", "3", "2"]:
        context.user_data["progress_data"]["grade"] = text
        await update.message.reply_text(
            f"Оценка {text} выбрана. Нажмите '✅ Сохранить' для завершения"
        )
    
    elif text == "« Отмена":
        await update.message.reply_text(
            "Заполнение прогресса отменено",
            reply_markup=get_teacher_main_keyboard()
        )
        context.user_data.pop("progress_data", None)
        context.user_data["teacher_state"] = "main"
    
    elif text == "« Назад":
        await handle_progress_topic(update, context)