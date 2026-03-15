"""
Обработка управления файлами (удаление)
"""

from telegram import Update, KeyboardButton, ReplyKeyboardMarkup
from telegram.ext import ContextTypes
from database.db_manager import db
from bot.keyboards import (
    get_teacher_main_keyboard, get_back_keyboard
)


async def show_file_management(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать список файлов для управления"""
    user_id = update.effective_user.id
    materials = db.get_materials_by_teacher(user_id)
    
    if not materials:
        await update.message.reply_text(
            "📂 У вас пока нет загруженных файлов.",
            reply_markup=get_teacher_main_keyboard()
        )
        return
    
    sections = {}
    for m in materials:
        section = m.get("section_name", "Без раздела")
        if section not in sections:
            sections[section] = []
        sections[section].append(m)
    
    keyboard = []
    for section in sections.keys():
        keyboard.append([KeyboardButton(f"📁 {section}")])
    
    keyboard.append([KeyboardButton("« Назад")])
    
    await update.message.reply_text(
        "🗑 **Управление файлами**\n\n"
        "Выберите раздел, чтобы увидеть файлы:",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    
    context.user_data["file_management"] = {
        "materials": materials,
        "sections": sections
    }
    context.user_data["teacher_state"] = "choosing_section_for_delete"


async def handle_section_for_delete(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Выбор раздела для удаления файлов"""
    text = update.message.text
    file_data = context.user_data.get("file_management", {})
    sections = file_data.get("sections", {})
    
    if text == "« Назад":
        await update.message.reply_text(
            "Панель учителя",
            reply_markup=get_teacher_main_keyboard()
        )
        context.user_data.pop("file_management", None)
        context.user_data["teacher_state"] = "main"
        return
    
    selected_section = None
    for section_name in sections.keys():
        if section_name in text:
            selected_section = section_name
            break
    
    if not selected_section:
        await update.message.reply_text(
            "Раздел не найден",
            reply_markup=get_teacher_main_keyboard()
        )
        return
    
    materials = sections[selected_section]
    
    keyboard = []
    for i, m in enumerate(materials[:10], 1):
        btn_text = f"{i}. {m.get('title', 'Без названия')[:30]}"
        keyboard.append([KeyboardButton(f"❌ {btn_text}")])
    
    keyboard.append([KeyboardButton("« Назад")])
    
    await update.message.reply_text(
        f"📁 **{selected_section}**\n\n"
        f"Найдено файлов: {len(materials)}\n\n"
        f"Нажмите на файл, чтобы удалить:",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    
    context.user_data["file_management"]["current_section"] = selected_section
    context.user_data["file_management"]["current_materials"] = materials
    context.user_data["teacher_state"] = "choosing_file_for_delete"


async def handle_file_for_delete(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Выбор файла для удаления"""
    text = update.message.text
    file_data = context.user_data.get("file_management", {})
    materials = file_data.get("current_materials", [])
    
    if text == "« Назад":
        await show_file_management(update, context)
        return
    
    if text.startswith("❌ "):
        file_desc = text[2:].strip()
        
        for i, m in enumerate(materials):
            btn_text = f"{i+1}. {m.get('title', 'Без названия')[:30]}"
            if btn_text == file_desc:
                context.user_data["file_to_delete"] = m
                
                await update.message.reply_text(
                    f"❓ **Подтверждение удаления**\n\n"
                    f"Файл: {m.get('title')}\n"
                    f"Раздел: {m.get('section_name')}\n"
                    f"Тема: {m.get('topic_name', 'Без темы')}\n\n"
                    f"Вы уверены?",
                    parse_mode="Markdown",
                    reply_markup=ReplyKeyboardMarkup([
                        [KeyboardButton("✅ Да, удалить")],
                        [KeyboardButton("❌ Нет, отмена")]
                    ], resize_keyboard=True)
                )
                context.user_data["teacher_state"] = "confirm_delete"
                return
    
    await update.message.reply_text("Файл не найден")


async def handle_delete_confirmation(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Подтверждение удаления файла"""
    text = update.message.text
    file_to_delete = context.user_data.get("file_to_delete")
    
    if not file_to_delete:
        await update.message.reply_text(
            "Ошибка: файл не выбран",
            reply_markup=get_teacher_main_keyboard()
        )
        context.user_data["teacher_state"] = "main"
        return
    
    if text == "✅ Да, удалить":
        deleted = db.delete_material(file_to_delete["id"])
        
        if deleted:
            await update.message.reply_text(
                f"✅ **Файл успешно удален!**\n\n"
                f"{deleted.get('title')}",
                parse_mode="Markdown"
            )
        else:
            await update.message.reply_text("❌ Ошибка при удалении файла")
        
        context.user_data.pop("file_to_delete", None)
        await show_file_management(update, context)
    
    elif text == "❌ Нет, отмена":
        context.user_data.pop("file_to_delete", None)
        await show_file_management(update, context)