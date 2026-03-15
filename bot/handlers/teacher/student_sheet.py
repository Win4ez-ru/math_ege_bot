"""
Управление Google Sheets для учеников
"""

from telegram import Update, KeyboardButton, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database.db_manager import db
from bot.keyboards import get_teacher_main_keyboard, get_back_keyboard
import re


async def show_sheet_management(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать меню управления Google Sheets"""
    keyboard = [
        [KeyboardButton("📊 Добавить/Изменить ссылку")],
        [KeyboardButton("📋 Показать все ссылки")],
        [KeyboardButton("❌ Ученики без ссылок")],
        [KeyboardButton("« Назад")]
    ]
    
    await update.message.reply_text(
        "📊 Управление Google Sheets\n\n"
        "Здесь вы можете добавлять ссылки на персональные таблицы учеников.\n"
        "Каждый ученик получит доступ к своей таблице вместо обычного прогресса.",
        # parse_mode="Markdown",  # Убрали Markdown
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    context.user_data["teacher_state"] = "sheet_menu"


async def handle_sheet_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка меню Google Sheets"""
    text = update.message.text
    
    if text == "« Назад":
        await update.message.reply_text(
            "Панель учителя",
            reply_markup=get_teacher_main_keyboard()
        )
        context.user_data["teacher_state"] = "main"
        return
    
    if text == "📊 Добавить/Изменить ссылку":
        await show_students_for_sheet(update, context)
    
    elif text == "📋 Показать все ссылки":
        await show_all_sheets(update, context)
    
    elif text == "❌ Ученики без ссылок":
        await show_students_without_sheet(update, context)


async def show_students_for_sheet(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать учеников для добавления ссылки"""
    students = db.get_students()
    
    if not students:
        await update.message.reply_text(
            "👥 Пока нет учеников.",
            reply_markup=get_teacher_main_keyboard()
        )
        return
    
    keyboard = []
    for student in students:
        name = student.get('note', student['first_name'])
        has_sheet = "✅" if student.get("sheet_url") else "❌"
        keyboard.append([KeyboardButton(f"{has_sheet} {name}")])
    
    keyboard.append([KeyboardButton("« Назад")])
    
    await update.message.reply_text(
        "📊 Выберите ученика\n\n"
        "✅ - есть ссылка\n"
        "❌ - нет ссылки",
        # parse_mode="Markdown",  # Убрали Markdown
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    context.user_data["teacher_state"] = "choose_student_for_sheet"


async def handle_student_for_sheet(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Выбор ученика для добавления ссылки"""
    text = update.message.text
    students = db.get_students()
    
    if text == "« Назад":
        await show_sheet_management(update, context)
        return
    
    # Убираем эмодзи из текста (✅ или ❌)
    clean_name = text[2:].strip() if len(text) > 2 else text
    
    # Ищем ученика
    selected_student = None
    for student in students:
        display_name = student.get('note', student['first_name'])
        if display_name == clean_name:
            selected_student = student
            break
    
    if selected_student:
        context.user_data["student_for_sheet"] = selected_student
        
        current_sheet = selected_student.get("sheet_url", "не установлена")
        
        await update.message.reply_text(
            f"📊 Настройка Google Sheet\n\n"
            f"Ученик: {selected_student.get('note', selected_student['first_name'])}\n"
            f"Текущая ссылка: {current_sheet}\n\n"
            f"Вставьте ссылку на Google Sheet:\n"
            f"(должна начинаться с https://docs.google.com/spreadsheets/...)",
            # parse_mode="Markdown",  # Убрали Markdown
            reply_markup=get_back_keyboard()
        )
        context.user_data["teacher_state"] = "waiting_sheet_url"
    else:
        await update.message.reply_text("Ученик не найден")


async def handle_sheet_url(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получение ссылки на Google Sheet"""
    text = update.message.text
    student = context.user_data.get("student_for_sheet")
    
    if text == "« Назад":
        await show_students_for_sheet(update, context)
        return
    
    if not student:
        await update.message.reply_text(
            "Ошибка: ученик не выбран",
            reply_markup=get_teacher_main_keyboard()
        )
        context.user_data["teacher_state"] = "main"
        return
    
    # Проверяем, что это ссылка на Google Sheets
    if not (text.startswith("https://docs.google.com/spreadsheets/") or 
            text.startswith("https://drive.google.com/")):
        await update.message.reply_text(
            "❌ Это не похоже на ссылку Google Sheets.\n"
            "Ссылка должна начинаться с https://docs.google.com/spreadsheets/...\n"
            "Попробуйте еще раз:",
            reply_markup=get_back_keyboard()
        )
        return
    
    # Сохраняем ссылку
    db.set_student_sheet(student["id"], text)
    
    await update.message.reply_text(
        f"✅ Ссылка сохранена!\n\n"
        f"Ученик: {student.get('note', student['first_name'])}\n"
        f"Ссылка: {text}\n\n"
        f"Теперь ученик будет видеть эту ссылку вместо обычного прогресса.",
        # parse_mode="Markdown",  # Убрали Markdown
        reply_markup=get_teacher_main_keyboard()
    )
    
    context.user_data.pop("student_for_sheet", None)
    context.user_data["teacher_state"] = "main"


async def show_all_sheets(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать все ссылки учеников"""
    students = db.get_students()
    
    if not students:
        await update.message.reply_text(
            "👥 Пока нет учеников.",
            reply_markup=get_teacher_main_keyboard()
        )
        return
    
    response = "📋 Все Google Sheets:\n\n"
    has_any = False
    
    for student in students:
        name = student.get('note', student['first_name'])
        sheet_url = student.get("sheet_url")
        
        if sheet_url:
            has_any = True
            response += f"{name}:\n"
            response += f"  🔗 {sheet_url}\n"
            if student.get("sheet_updated_at"):
                date = student["sheet_updated_at"][:10]
                response += f"  📅 Обновлено: {date}\n"
            response += "\n"
    
    if not has_any:
        response += "Пока нет ни одной ссылки."
    
    # Добавляем inline-кнопки для быстрого перехода
    keyboard = []
    for student in students:
        if student.get("sheet_url"):
            name = student.get('note', student['first_name'])[:15]
            keyboard.append([InlineKeyboardButton(
                f"📋 {name}", 
                url=student["sheet_url"]
            )])
    
    if keyboard:
        keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="back_to_sheet_menu")])
        reply_markup = InlineKeyboardMarkup(keyboard)
    else:
        reply_markup = get_back_keyboard()
    
    await update.message.reply_text(
        response,
        # parse_mode="Markdown",  # Убрали Markdown
        reply_markup=reply_markup
    )


async def show_students_without_sheet(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать учеников без ссылок"""
    students = db.get_students_without_sheet()
    
    if not students:
        await update.message.reply_text(
            "✅ У всех учеников есть ссылки на Google Sheets!",
            reply_markup=get_back_keyboard()
        )
        return
    
    response = "❌ Ученики без ссылок:\n\n"
    for i, student in enumerate(students, 1):
        name = student.get('note', student['first_name'])
        response += f"{i}. {name}\n"
    
    response += f"\nВсего: {len(students)}"
    
    keyboard = [
        [KeyboardButton("📊 Добавить ссылки")],
        [KeyboardButton("« Назад")]
    ]
    
    await update.message.reply_text(
        response,
        # parse_mode="Markdown",  # Убрали Markdown
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )