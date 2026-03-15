"""
Основной обработчик сообщений от учителя с маршрутизацией
"""

from telegram import Update, KeyboardButton, ReplyKeyboardMarkup
from telegram.ext import ContextTypes
from database.db_manager import db
from bot.keyboards import (
    get_teacher_main_keyboard, get_main_keyboard, get_sections_keyboard
)
from bot.handlers.teacher.upload import (
    handle_section_for_upload, handle_category_choice,
    handle_topic_for_upload, handle_file_upload,
    handle_link_upload
)
from bot.handlers.teacher.homework import (
    start_homework_creation, handle_simple_student_choice,
    handle_section_for_homework, handle_homework_title,
    handle_homework_description, handle_homework_files,
    handle_homework_file_upload, finalize_homework
)
from bot.handlers.teacher.progress import (
    start_progress, handle_progress_student,
    handle_progress_section, handle_progress_topic,
    handle_progress_grade
)
from bot.handlers.teacher.file_management import (
    show_file_management, handle_section_for_delete,
    handle_file_for_delete, handle_delete_confirmation
)
from bot.handlers.teacher.homework_check import (
    check_homework, handle_check_menu, show_new_submissions,
    show_archive_submissions, handle_check_student,
    handle_check_homework, show_new_homework_for_grading,
    show_archived_homework, handle_check_grading
)
from bot.handlers.teacher.stats import show_stats
from bot.handlers.teacher.students import (
    show_students_menu, handle_students_menu,
    handle_student_for_delete, confirm_student_deletion,
    handle_student_for_rename, handle_new_student_name,
    show_students_list
)
from bot.handlers.teacher.student_sheet import (
    show_sheet_management, handle_sheet_menu,
    handle_student_for_sheet, handle_sheet_url
)


async def handle_teacher_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка сообщений от учителя"""
    text = update.message.text
    user_id = update.effective_user.id
    
    if not db.is_admin(user_id):
        return
    
    state = context.user_data.get("teacher_state", "main")
    
    print(f"👨‍🏫 Режим учителя: {state}, текст: {text}")
    
    # Глобальная обработка кнопки "Назад" для всех состояний
    if text == "« Назад":
        await handle_back_button(update, context, state)
        return
    
    # Главное меню учителя
    if text == "👨‍🏫 Выйти из режима учителя":
        await update.message.reply_text(
            "Выход из режима учителя",
            reply_markup=get_main_keyboard(is_teacher=True)
        )
        context.user_data.clear()
        return
    
    elif text == "📤 Загрузить материал":
        await update.message.reply_text(
            "Выберите раздел математики:",
            reply_markup=get_sections_keyboard()
        )
        context.user_data["teacher_state"] = "choosing_section_for_upload"
        return
    
    elif text == "📝 Создать карточки":
        from bot.handlers.teacher_quiz_creator import quiz_create_start
        return await quiz_create_start(update, context)
    
    elif text == "📋 Создать ДЗ":
        await start_homework_creation(update, context)
        return
    
    elif text == "📝 Заполнить прогресс":
        await start_progress(update, context)
        return
    
    elif text == "👥 Мои ученики":
        await show_students_list(update, context)
        return
    
    elif text == "📊 Google Sheets":
        await show_sheet_management(update, context)
        return

    elif text == "🗑 Управление файлами":
        await show_file_management(update, context)
        return
    
    elif text == "✅ Проверить ДЗ":
        await check_homework(update, context)
        return
    
    # === ОБРАБОТКА СОСТОЯНИЙ УЧЕНИКОВ ===
    if state == "students_main_menu":
        await handle_students_menu(update, context)
        return
    elif state == "choose_student_for_delete":
        await handle_student_for_delete(update, context)
        return
    elif state == "choose_student_for_rename":
        await handle_student_for_rename(update, context)
        return
    elif state == "waiting_new_student_name":
        await handle_new_student_name(update, context)
        return
    elif state == "confirm_student_deletion":
        await confirm_student_deletion(update, context)
        return
    
    # === ОСТАЛЬНЫЕ СОСТОЯНИЯ ===
    await handle_states(update, context, state, text)


async def handle_back_button(update: Update, context: ContextTypes.DEFAULT_TYPE, state):
    """Обработка кнопки назад - ВСЕГДА ТОЛЬКО НА 1 ШАГ"""
    text = update.message.text
    
    from bot.keyboards import (
        get_topics_keyboard, get_teacher_categories_keyboard,
        get_sections_keyboard, get_teacher_main_keyboard, get_back_keyboard
    )
    
    # Словарь состояний и их предыдущих состояний
    back_states = {
        "waiting_file": "choosing_topic_for_upload",
        "waiting_link": "choosing_topic_for_upload",
        "choosing_topic_for_upload": "choosing_category",
        "choosing_category": "choosing_section_for_upload",
        "choosing_section_for_upload": "main",
        
        "waiting_homework_files": "waiting_homework_description",
        "waiting_homework_description": "waiting_homework_title",
        "waiting_homework_title": "choosing_section_for_homework",
        "choosing_section_for_homework": "choosing_students_simple",
        "choosing_students_simple": "main",
        
        "check_grading": "check_select_homework",
        "check_select_homework": "check_select_student",
        "check_select_student": "check_menu",
        "check_menu": "main",
        
        "progress_grade": "progress_topic",
        "progress_topic": "progress_section",
        "progress_section": "progress_student",
        "progress_student": "main",
        
        "students_main_menu": "main",
        "choose_student_for_delete": "students_main_menu",
        "choose_student_for_rename": "students_main_menu",
        "waiting_new_student_name": "choose_student_for_rename",
        "confirm_student_deletion": "choose_student_for_delete",
        
        "choosing_section_for_delete": "main",
        "choosing_file_for_delete": "choosing_section_for_delete",
        "confirm_delete": "choosing_file_for_delete",
    }
    
    # Находим предыдущее состояние
    prev_state = back_states.get(state)
    
    if not prev_state:
        # Если нет маппинга - в главное меню
        await update.message.reply_text(
            "Панель учителя",
            reply_markup=get_teacher_main_keyboard()
        )
        context.user_data["teacher_state"] = "main"
        return
    
    # Переходим в предыдущее состояние
    context.user_data["teacher_state"] = prev_state
    
    # Вызываем соответствующую функцию для предыдущего состояния
    if prev_state == "choosing_topic_for_upload":
        section = context.user_data.get("current_section")
        if section:
            await update.message.reply_text(
                "Выберите тему:",
                reply_markup=get_topics_keyboard(section["id"])
            )
        else:
            await update.message.reply_text(
                "Выберите категорию:",
                reply_markup=get_teacher_categories_keyboard()
            )
    
    elif prev_state == "choosing_category":
        await update.message.reply_text(
            "Выберите категорию:",
            reply_markup=get_teacher_categories_keyboard()
        )
    
    elif prev_state == "choosing_section_for_upload":
        await update.message.reply_text(
            "Выберите раздел математики:",
            reply_markup=get_sections_keyboard()
        )
    
    elif prev_state == "choosing_students_simple":
        await start_homework_creation(update, context)
    
    elif prev_state == "choosing_section_for_homework":
        await update.message.reply_text(
            "Выберите раздел математики:",
            reply_markup=get_sections_keyboard()
        )
    
    elif prev_state == "waiting_homework_title":
        await update.message.reply_text(
            "Введите название домашнего задания:",
            reply_markup=get_back_keyboard()
        )
    
    elif prev_state == "waiting_homework_description":
        await update.message.reply_text(
            "Введите описание задания (или нажмите 'Пропустить'):",
            reply_markup=ReplyKeyboardMarkup([
                [KeyboardButton("⏭️ Пропустить описание")],
                [KeyboardButton("« Назад")]
            ], resize_keyboard=True)
        )
    
    elif prev_state == "check_menu":
        await check_homework(update, context)
    
    elif prev_state == "check_select_student":
        mode = context.user_data.get("check_homework", {}).get("mode", "new")
        if mode == "new":
            await show_new_submissions(update, context)
        else:
            await show_archive_submissions(update, context)
    
    elif prev_state == "check_select_homework":
        from bot.handlers.teacher.homework_check import handle_check_student
        await handle_check_student(update, context)
    
    elif prev_state == "students_main_menu":
        await show_students_menu(update, context)
    
    elif prev_state == "choose_student_for_delete":
        await show_students_menu(update, context)
    
    elif prev_state == "choose_student_for_rename":
        await show_students_menu(update, context)
    
    elif prev_state == "progress_student":
        await start_progress(update, context)
    
    elif prev_state == "progress_section":
        await update.message.reply_text(
            "Выберите раздел математики:",
            reply_markup=get_sections_keyboard()
        )
    
    elif prev_state == "progress_topic":
        section = context.user_data.get("progress_data", {}).get("section")
        if section:
            topics = db.get_topics_by_section(section["id"])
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
    
    elif prev_state == "main":
        await update.message.reply_text(
            "Панель учителя",
            reply_markup=get_teacher_main_keyboard()
        )
    
    else:
        # По умолчанию - главное меню
        await update.message.reply_text(
            "Панель учителя",
            reply_markup=get_teacher_main_keyboard()
        )
        context.user_data["teacher_state"] = "main"


async def handle_states(update: Update, context: ContextTypes.DEFAULT_TYPE, state, text):
    """Обработка различных состояний"""
    
    # Выбор раздела для загрузки
    if state == "choosing_section_for_upload":
        await handle_section_for_upload(update, context)
    
    # Выбор категории для загрузки
    elif state == "choosing_category":
        await handle_category_choice(update, context)
    
    # Выбор темы для загрузки
    elif state == "choosing_topic_for_upload":
        await handle_topic_for_upload(update, context)
    
    # Ожидание файла/ссылки
    elif state == "waiting_file":
        await handle_file_upload(update, context)
    
    elif state == "waiting_link":
        await handle_link_upload(update, context)
    
    elif state == "waiting_quiz":
        await handle_quiz_upload(update, context)
    
    # Создание ДЗ
    elif state == "choosing_students_simple":
        await handle_simple_student_choice(update, context)
    
    elif state == "choosing_section_for_homework":
        await handle_section_for_homework(update, context)
    
    elif state == "waiting_homework_title":
        await handle_homework_title(update, context)
    
    elif state == "waiting_homework_description":
        await handle_homework_description(update, context)
    
    elif state == "waiting_homework_files":
        await handle_homework_files(update, context)
    
    # Управление файлами
    elif state == "choosing_section_for_delete":
        await handle_section_for_delete(update, context)
    
    elif state == "choosing_file_for_delete":
        await handle_file_for_delete(update, context)
    
    elif state == "confirm_delete":
        await handle_delete_confirmation(update, context)
    
    # Проверка ДЗ
    elif state == "check_menu":
        await handle_check_menu(update, context)
    
    elif state == "check_select_student":
        await handle_check_student(update, context)
    
    elif state == "check_select_homework":
        await handle_check_homework(update, context)
    
    elif state == "check_grading":
        await handle_check_grading(update, context)
    
    # Заполнение прогресса
    elif state == "progress_student":
        await handle_progress_student(update, context)
    
    elif state == "progress_section":
        await handle_progress_section(update, context)
    
    elif state == "progress_topic":
        await handle_progress_topic(update, context)
    
    elif state == "progress_grade":
        await handle_progress_grade(update, context)

    elif state == "sheet_menu":
        await handle_sheet_menu(update, context)
    elif state == "choose_student_for_sheet":
        await handle_student_for_sheet(update, context)
    elif state == "waiting_sheet_url":
        await handle_sheet_url(update, context)
    
    else:
        await update.message.reply_text(
            "Используйте кнопки меню",
            reply_markup=get_teacher_main_keyboard()
        )