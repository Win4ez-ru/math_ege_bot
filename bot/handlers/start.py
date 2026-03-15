from telegram import Update
from telegram.ext import ContextTypes
from database.db_manager import db
from bot.keyboards import get_main_keyboard
from datetime import datetime

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработчик /start"""
    user = update.effective_user
    
    # Регистрируем пользователя
    if not db.get_user(user.id):
        user_data = {
            "id": user.id,
            "first_name": user.first_name,
            "username": user.username,
            "registered_at": datetime.now().isoformat()
        }
        db.save_user(user.id, user_data)
        
        # Если это ученик (не админ), добавляем в список учеников
        if not db.is_admin(user.id):
            db.add_student(user.id, {
                "id": user.id,
                "first_name": user.first_name,
                "username": user.username,
                "note": user.first_name,  # Важно: поле note для отображаемого имени
                "added_at": datetime.now().isoformat()
            })
            print(f"✅ Новый ученик: {user.first_name}")
    
    is_teacher = db.is_admin(user.id)
    
    await update.message.reply_text(
        f"👋 Привет, {user.first_name}!\n\n"
        f"📐 **Бот для подготовки к ЕГЭ и ОГЭ по математике**\n\n"
        f"Доступные разделы:\n"
        f"• 📐 ЕГЭ База\n"
        f"• 📈 ЕГЭ Профиль\n"
        f"• 📏 ОГЭ\n"
        f"• 🎓 Школьная программа\n\n"
        f"Выбери раздел в меню.",
        parse_mode="Markdown",
        reply_markup=get_main_keyboard(is_teacher=is_teacher)
    )
