"""
Управление учениками (удаление и переименование)
"""

from telegram import Update, KeyboardButton, ReplyKeyboardMarkup
from telegram.ext import ContextTypes
from database.db_manager import db
from bot.keyboards import get_teacher_main_keyboard, get_back_keyboard

async def show_students_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать простой список учеников (без управления)"""
    students = db.get_students()
    
    if not students:
        await update.message.reply_text(
            "👥 Пока нет учеников. Ученики появляются здесь после того, как запустят бота.",
            reply_markup=get_teacher_main_keyboard()
        )
        return
    
    # Формируем сообщение со списком учеников
    response = "👥 Список учеников:\n\n"  # Убрали **
    for i, student in enumerate(students, 1):
        # Получаем имя для отображения
        display_name = student.get('note') or student.get('first_name', 'Без имени')
        response += f"{i}. {display_name}\n"
        
        # Добавляем username если есть
        if student.get('username'):
            response += f"   👤 @{student['username']}\n"
        
        # Добавляем ID
        response += f"   🆔 {student.get('id', 'Нет ID')}\n"
        
        # Добавляем информацию о Google Sheet если есть
        if student.get('sheet_url'):
            response += f"   📊 Есть Google Sheet\n"
        
        response += "\n"
    
    # Добавляем статистику
    students_with_sheet = sum(1 for s in students if s.get('sheet_url'))
    response += f"📊 Всего учеников: {len(students)}\n"
    response += f"📊 С Google Sheets: {students_with_sheet}"
    
    # Добавляем кнопки для управления
    keyboard = [
        [KeyboardButton("❌ Удалить ученика")],
        [KeyboardButton("✏️ Переименовать ученика")],
        [KeyboardButton("📊 Управление Google Sheets")],
        [KeyboardButton("« Назад")]
    ]
    
    await update.message.reply_text(
        response,
        # parse_mode="Markdown",  # Закомментировали или удалили
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    
    context.user_data["teacher_state"] = "students_main_menu"

async def show_students_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать меню управления учениками"""
    students = db.get_students()
    
    if not students:
        await update.message.reply_text(
            "👥 Пока нет учеников.",
            reply_markup=get_teacher_main_keyboard()
        )
        return
    
    keyboard = [
        [KeyboardButton("❌ Удалить ученика")],
        [KeyboardButton("✏️ Переименовать ученика")],
        [KeyboardButton("« Назад")]
    ]
    
    await update.message.reply_text(
        "👥 Управление учениками\n\n"  # Убрали **
        "Выберите действие:",
        # parse_mode="Markdown",  # Закомментировали
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    context.user_data["teacher_state"] = "students_main_menu"

async def handle_students_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка выбора в меню учеников"""
    text = update.message.text
    students = db.get_students()
    
    if text == "« Назад":
        await update.message.reply_text(
            "Панель учителя",
            reply_markup=get_teacher_main_keyboard()
        )
        context.user_data["teacher_state"] = "main"
        return
    
    if text == "❌ Удалить ученика":
        if not students:
            await update.message.reply_text(
                "👥 Пока нет учеников.",
                reply_markup=get_teacher_main_keyboard()
            )
            context.user_data["teacher_state"] = "main"
            return
        
        # Показываем список учеников для удаления
        keyboard = []
        for student in students:
            name = student.get('note', student['first_name'])
            keyboard.append([KeyboardButton(f"❌ {name}")])
        keyboard.append([KeyboardButton("« Назад")])
        
        await update.message.reply_text(
            "❌ **Удаление ученика**\n\n"
            "Выберите ученика для удаления.\n"
            "Это действие нельзя отменить!",
            parse_mode="Markdown",
            reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        )
        context.user_data["teacher_state"] = "choose_student_for_delete"
        return
    
    elif text == "✏️ Переименовать ученика":
        if not students:
            await update.message.reply_text(
                "👥 Пока нет учеников.",
                reply_markup=get_teacher_main_keyboard()
            )
            context.user_data["teacher_state"] = "main"
            return
        
        # Показываем список учеников для переименования
        keyboard = []
        for student in students:
            current_name = student.get('note', student['first_name'])
            keyboard.append([KeyboardButton(f"✏️ {current_name}")])
        keyboard.append([KeyboardButton("« Назад")])
        
        await update.message.reply_text(
            "✏️ **Переименование ученика**\n\n"
            "Выберите ученика:",
            parse_mode="Markdown",
            reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        )
        context.user_data["teacher_state"] = "choose_student_for_rename"
        return


# ========== УДАЛЕНИЕ ==========

async def handle_student_for_delete(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Выбор ученика для удаления"""
    text = update.message.text
    students = db.get_students()
    
    if text == "« Назад":
        await show_students_menu(update, context)
        return
    
    if text.startswith("❌ "):
        student_name = text[2:].strip()
        
        # Ищем ученика по имени
        selected_student = None
        for student in students:
            if student.get('note', student['first_name']) == student_name:
                selected_student = student
                break
        
        if selected_student:
            # Запрашиваем подтверждение
            context.user_data["student_to_delete"] = selected_student
            
            await update.message.reply_text(
                f"❓ Подтверждение удаления\n\n"
                f"Ученик: {student_name}\n"
                f"ID: {selected_student['id']}\n\n"
                f"Вы уверены, что хотите удалить этого ученика?\n"
                f"Все его данные (прогресс, ответы на ДЗ) будут потеряны!",
                # parse_mode="Markdown",  # Убрали Markdown
                reply_markup=ReplyKeyboardMarkup([
                    [KeyboardButton("✅ Да, удалить")],
                    [KeyboardButton("❌ Нет, отмена")]
                ], resize_keyboard=True)
            )
            context.user_data["teacher_state"] = "confirm_student_deletion"
        else:
            await update.message.reply_text("Ученик не найден")
    else:
        await update.message.reply_text("Выберите ученика из списка")

async def confirm_student_deletion(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Подтверждение удаления ученика"""
    text = update.message.text
    student_to_delete = context.user_data.get("student_to_delete")
    
    if not student_to_delete:
        await update.message.reply_text(
            "Ошибка: ученик не выбран",
            reply_markup=get_teacher_main_keyboard()
        )
        context.user_data["teacher_state"] = "main"
        return
    
    if text == "✅ Да, удалить":
        # Удаляем ученика
        deleted = db.delete_student(student_to_delete["id"])
        
        if deleted:
            await update.message.reply_text(
                f"✅ Ученик {student_to_delete.get('note', student_to_delete['first_name'])} успешно удален!"
            )
        else:
            await update.message.reply_text("❌ Ошибка при удалении ученика")
        
        # Возвращаемся к меню учеников
        context.user_data.pop("student_to_delete", None)
        await show_students_menu(update, context)
    
    elif text == "❌ Нет, отмена":
        context.user_data.pop("student_to_delete", None)
        await show_students_menu(update, context)
    
    elif text == "« Назад":
        context.user_data.pop("student_to_delete", None)
        await show_students_menu(update, context)

# ========== ПЕРЕИМЕНОВАНИЕ ==========

async def handle_student_for_rename(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Выбор ученика для переименования"""
    text = update.message.text
    students = db.get_students()
    
    if text == "« Назад":
        await show_students_menu(update, context)
        return
    
    if text.startswith("✏️ "):
        current_name = text[2:].strip()
        
        # Ищем ученика
        selected_student = None
        for student in students:
            if student.get('note', student['first_name']) == current_name:
                selected_student = student
                break
        
        if selected_student:
            context.user_data["student_to_rename"] = selected_student
            await update.message.reply_text(
                f"✏️ **Переименование**\n\n"
                f"Текущее имя: {current_name}\n"
                f"Введите новое имя для этого ученика:",
                parse_mode="Markdown",
                reply_markup=get_back_keyboard()
            )
            context.user_data["teacher_state"] = "waiting_new_student_name"
        else:
            await update.message.reply_text("Ученик не найден")
    else:
        await update.message.reply_text("Выберите ученика из списка")


async def handle_new_student_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Получение нового имени ученика"""
    text = update.message.text
    student = context.user_data.get("student_to_rename")
    
    if text == "« Назад":
        await show_students_menu(update, context)
        return
    
    if not student:
        await update.message.reply_text(
            "Ошибка: ученик не выбран",
            reply_markup=get_teacher_main_keyboard()
        )
        context.user_data["teacher_state"] = "main"
        return
    
    # Обновляем имя в базе данных
    student_id = str(student["id"])
    if student_id in db.data["students"]:
        db.data["students"][student_id]["note"] = text
        db.save()
        
        await update.message.reply_text(
            f"✅ Имя ученика успешно изменено!\n\n"
            f"Новое отображаемое имя: {text}",
            reply_markup=get_teacher_main_keyboard()
        )
    else:
        await update.message.reply_text(
            "❌ Ошибка при сохранении имени",
            reply_markup=get_teacher_main_keyboard()
        )
    
    context.user_data.pop("student_to_rename", None)
    context.user_data["teacher_state"] = "main"