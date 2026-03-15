"""
Обработка проверки домашних заданий
"""

from telegram import Update, KeyboardButton, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database.db_manager import db
from bot.keyboards import (
    get_teacher_main_keyboard, get_back_keyboard
)


async def check_homework(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Начать проверку ДЗ - показать выбор: новые или все"""
    keyboard = [
        [KeyboardButton("🆕 Новые ответы")],
        [KeyboardButton("📚 Архив проверенных")],
        [KeyboardButton("« Назад")]
    ]
    
    await update.message.reply_text(
        "✅ **Проверка домашних заданий**\n\n"
        "Выберите категорию:",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    context.user_data["teacher_state"] = "check_menu"


async def handle_check_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка выбора в меню проверки"""
    text = update.message.text
    
    if text == "🆕 Новые ответы":
        await show_new_submissions(update, context)
    elif text == "📚 Архив проверенных":
        await show_archive_submissions(update, context)
    elif text == "« Назад":
        await update.message.reply_text(
            "Панель учителя",
            reply_markup=get_teacher_main_keyboard()
        )
        context.user_data["teacher_state"] = "main"


async def show_new_submissions(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать новые (непроверенные) ответы"""
    submissions = db.get_homeworks_with_submissions()
    
    new_submissions = []
    for sub in submissions:
        homework = db.get_homework_by_id(sub["homework_id"])
        if homework:
            graded = homework.get("graded", {})
            if str(sub["student_id"]) not in graded:
                new_submissions.append(sub)
    
    if not new_submissions:
        await update.message.reply_text(
            "📭 Нет новых ответов на проверку.",
            reply_markup=get_teacher_main_keyboard()
        )
        return
    
    students_dict = {}
    for sub in new_submissions:
        student_id = sub["student_id"]
        if student_id not in students_dict:
            student = db.get_student(student_id)
            student_name = student.get('note', f"Ученик {student_id}") if student else f"Ученик {student_id}"
            students_dict[student_id] = {
                "name": student_name,
                "submissions": []
            }
        students_dict[student_id]["submissions"].append(sub)
    
    context.user_data["check_homework"] = {
        "students": students_dict,
        "mode": "new",
        "current_student": None,
        "current_submission": None
    }
    
    keyboard = []
    for student_id, data in students_dict.items():
        count = len(data["submissions"])
        keyboard.append([KeyboardButton(f"👤 {data['name']} ({count} новых)")])
    
    keyboard.append([KeyboardButton("« Назад")])
    
    sent_message = await update.message.reply_text(
        "🆕 **Новые ответы на проверку**\n\n"
        "Выберите ученика:",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    
    context.user_data["last_menu_message_id"] = sent_message.message_id
    context.user_data["teacher_state"] = "check_select_student"


async def show_archive_submissions(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать архив проверенных ДЗ"""
    submissions = db.get_homeworks_with_submissions()
    
    archived = []
    for sub in submissions:
        homework = db.get_homework_by_id(sub["homework_id"])
        if homework:
            graded = homework.get("graded", {})
            grade_info = graded.get(str(sub["student_id"]))
            if grade_info:
                sub["grade"] = grade_info.get("grade")
                sub["graded_at"] = grade_info.get("graded_at")
                archived.append(sub)
    
    if not archived:
        await update.message.reply_text(
            "📭 В архиве пока нет проверенных ДЗ.",
            reply_markup=get_teacher_main_keyboard()
        )
        return
    
    students_dict = {}
    for sub in archived:
        student_id = sub["student_id"]
        if student_id not in students_dict:
            student = db.get_student(student_id)
            student_name = student.get('note', f"Ученик {student_id}") if student else f"Ученик {student_id}"
            students_dict[student_id] = {
                "name": student_name,
                "submissions": []
            }
        students_dict[student_id]["submissions"].append(sub)
    
    context.user_data["check_homework"] = {
        "students": students_dict,
        "mode": "archive",
        "current_student": None,
        "current_submission": None
    }
    
    keyboard = []
    for student_id, data in students_dict.items():
        count = len(data["submissions"])
        keyboard.append([KeyboardButton(f"👤 {data['name']} ({count} проверенных)")])
    
    keyboard.append([KeyboardButton("« Назад")])
    
    sent_message = await update.message.reply_text(
        "📚 **Архив проверенных ДЗ**\n\n"
        "Выберите ученика:",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    
    context.user_data["last_menu_message_id"] = sent_message.message_id
    context.user_data["teacher_state"] = "check_select_student"


async def handle_check_student(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Выбор ученика для проверки/просмотра"""
    text = update.message.text
    check_data = context.user_data.get("check_homework", {})
    students = check_data.get("students", {})
    
    if text == "« Назад":
        last_msg_id = context.user_data.get("last_menu_message_id")
        if last_msg_id:
            try:
                await context.bot.delete_message(
                    chat_id=update.effective_chat.id,
                    message_id=last_msg_id
                )
            except:
                pass
        
        await check_homework(update, context)
        return
    
    selected_student = None
    selected_id = None
    
    for student_id, data in students.items():
        if data['name'] in text:
            selected_student = data
            selected_id = student_id
            break
    
    if not selected_student:
        await update.message.reply_text("Ученик не найден")
        return
    
    check_data["current_student"] = {
        "id": selected_id,
        "name": selected_student["name"]
    }
    
    keyboard = []
    for sub in selected_student["submissions"]:
        if check_data.get("mode") == "archive":
            btn_text = f"📋 {sub['homework_title']} (⭐ {sub['grade']})"
        else:
            btn_text = f"📋 {sub['homework_title']} ({sub['submitted_at'][:10]})"
        keyboard.append([KeyboardButton(f"📌 {btn_text}")])
    
    keyboard.append([KeyboardButton("« Назад")])
    
    mode_text = "новые ответы" if check_data.get("mode") == "new" else "проверенные ДЗ"
    
    sent_message = await update.message.reply_text(
        f"👤 **{selected_student['name']}**\n\n"
        f"Выберите {mode_text} для просмотра:",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    
    context.user_data["last_menu_message_id"] = sent_message.message_id
    context.user_data["teacher_state"] = "check_select_homework"


async def handle_check_homework(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Выбор конкретного ДЗ для проверки/просмотра"""
    text = update.message.text
    check_data = context.user_data.get("check_homework", {})
    current_student = check_data.get("current_student", {})
    students = check_data.get("students", {})
    mode = check_data.get("mode", "new")
    
    if text == "« Назад":
        last_msg_id = context.user_data.get("last_menu_message_id")
        if last_msg_id:
            try:
                await context.bot.delete_message(
                    chat_id=update.effective_chat.id,
                    message_id=last_msg_id
                )
            except:
                pass
        
        if mode == "new":
            await show_new_submissions(update, context)
        else:
            await show_archive_submissions(update, context)
        return
    
    student_data = students.get(current_student["id"])
    selected_submission = None
    
    for sub in student_data["submissions"]:
        if sub['homework_title'] in text:
            selected_submission = sub
            break
    
    if not selected_submission:
        await update.message.reply_text("Домашнее задание не найдено")
        return
    
    if mode == "archive":
        await show_archived_homework(update, context, selected_submission, current_student)
    else:
        await show_new_homework_for_grading(update, context, selected_submission, current_student)


async def show_new_homework_for_grading(update: Update, context: ContextTypes.DEFAULT_TYPE, submission, student):
    """Показать новое ДЗ для выставления оценки"""
    answers = db.get_student_submissions(
        submission["homework_id"], 
        student["id"]
    )
    
    check_data = context.user_data.get("check_homework", {})
    check_data["current_submission"] = {
        "homework_id": submission["homework_id"],
        "homework_title": submission["homework_title"],
        "answers": answers
    }
    
    await update.message.reply_text(
        f"📋 **Проверка: {submission['homework_title']}**\n\n"
        f"Ученик: {student['name']}\n"
        f"Файлов в ответе: {len(answers)}",
        parse_mode="Markdown"
    )
    
    for answer in answers:
        try:
            if answer.get("type") == "document":
                await update.message.reply_document(
                    document=answer["file_id"],
                    caption=f"📎 Ответ на задание"
                )
            elif answer.get("type") == "photo":
                await update.message.reply_photo(
                    photo=answer["file_id"],
                    caption=f"📎 Ответ на задание"
                )
        except Exception as e:
            print(f"Ошибка при отправке файла: {e}")
    
    keyboard = [
        [KeyboardButton("5"), KeyboardButton("4")],
        [KeyboardButton("3"), KeyboardButton("2")],
        [KeyboardButton("✅ Поставить оценку")]
    ]
    
    await update.message.reply_text(
        "Просмотрите ответ и поставьте оценку:",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    context.user_data["teacher_state"] = "check_grading"


async def show_archived_homework(update: Update, context: ContextTypes.DEFAULT_TYPE, submission, student):
    """Показать информацию о проверенном ДЗ"""
    homework = db.get_homework_by_id(submission["homework_id"])
    grade_info = homework.get("graded", {}).get(str(student["id"]), {})
    
    message = (
        f"📋 **{submission['homework_title']}**\n\n"
        f"👤 Ученик: {student['name']}\n"
        f"⭐ **Оценка: {grade_info.get('grade', '?')}**\n"
        f"📅 Проверено: {grade_info.get('graded_at', '')[:10]}\n"
    )
    
    if grade_info.get("comment"):
        message += f"📝 Комментарий: {grade_info.get('comment')}\n"
    
    await update.message.reply_text(
        message,
        parse_mode="Markdown"
    )
    
    answers = db.get_student_submissions(submission["homework_id"], student["id"])
    
    if answers:
        await update.message.reply_text("📎 **Файлы ответа:**", parse_mode="Markdown")
        for answer in answers:
            try:
                if answer.get("type") == "document":
                    await update.message.reply_document(
                        document=answer["file_id"],
                        caption=f"📎 Ответ"
                    )
                elif answer.get("type") == "photo":
                    await update.message.reply_photo(
                        photo=answer["file_id"],
                        caption=f"📎 Ответ"
                    )
            except Exception as e:
                print(f"Ошибка при отправке файла: {e}")
    
    await update.message.reply_text(
        "Выберите действие:",
        reply_markup=get_back_keyboard()
    )


async def handle_check_grading(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Выставление оценки за ДЗ"""
    text = update.message.text
    check_data = context.user_data.get("check_homework", {})
    current_student = check_data.get("current_student", {})
    current_submission = check_data.get("current_submission", {})
    
    if text == "« Назад":
        await handle_check_student(update, context)
        return
    
    if text == "✅ Поставить оценку":
        grade = context.user_data.get("current_grade")
        if not grade:
            await update.message.reply_text("Сначала выберите оценку!")
            return
        
        db.grade_homework(
            homework_id=current_submission["homework_id"],
            student_id=current_student["id"],
            grade=grade,
            comment="Проверено учителем"
        )
        
        await update.message.reply_text(
            f"✅ Оценка {grade} выставлена!\n\n"
            f"Ученик: {current_student['name']}\n"
            f"Задание: {current_submission['homework_title']}",
            reply_markup=get_teacher_main_keyboard()
        )
        
        context.user_data.pop("check_homework", None)
        context.user_data.pop("current_grade", None)
        context.user_data["teacher_state"] = "main"
        return
    
    if text in ["5", "4", "3", "2"]:
        context.user_data["current_grade"] = text
        await update.message.reply_text(
            f"Оценка {text} выбрана. Нажмите '✅ Поставить оценку' для подтверждения."
        )