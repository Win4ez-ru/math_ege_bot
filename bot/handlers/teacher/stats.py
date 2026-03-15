"""
Обработка статистики
"""

from telegram import Update
from telegram.ext import ContextTypes
from database.db_manager import db
from bot.keyboards import get_teacher_main_keyboard


async def show_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать статистику"""
    stats = f"📊 Статистика:\n\n"
    stats += f"👥 Учеников: {len(db.get_students())}\n"
    stats += f"📚 Всего материалов: {len(db.data.get('materials', []))}\n\n"
    
    sections = db.get_sections()
    for section in sections:
        section_materials = [m for m in db.data.get('materials', []) if m.get('section_id') == section['id']]
        stats += f"{section['icon']} {section['name']}: {len(section_materials)} материалов\n"
    
    await update.message.reply_text(
        stats,
        reply_markup=get_teacher_main_keyboard()
    )