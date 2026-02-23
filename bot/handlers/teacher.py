from telegram import Update, KeyboardButton, ReplyKeyboardMarkup
from telegram.ext import ContextTypes
from database.db_manager import db
from bot.keyboards import (
    get_teacher_main_keyboard, get_teacher_categories_keyboard,
    get_sections_keyboard, get_back_keyboard, get_main_keyboard,
    get_topics_keyboard, get_material_categories
)
from config.settings import UPLOADS_DIR
import os
from datetime import datetime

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
        # В зависимости от текущего состояния возвращаемся на нужный уровень
        if state in ["waiting_file", "waiting_link", "waiting_video", "waiting_quiz"]:
            # Возврат к выбору темы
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
            context.user_data["teacher_state"] = "choosing_topic_for_upload"
        
        elif state == "choosing_topic_for_upload":
            # Возврат к выбору категории
            await update.message.reply_text(
                "Выберите категорию:",
                reply_markup=get_teacher_categories_keyboard()
            )
            context.user_data["teacher_state"] = "choosing_category"
        
        elif state == "choosing_category":
            # Возврат к выбору раздела
            await update.message.reply_text(
                "Выберите раздел математики:",
                reply_markup=get_sections_keyboard()
            )
            context.user_data["teacher_state"] = "choosing_section_for_upload"
        
        elif state == "choosing_section_for_upload":
            # Возврат в главное меню
            await update.message.reply_text(
                "Панель учителя",
                reply_markup=get_teacher_main_keyboard()
            )
            context.user_data["teacher_state"] = "main"
        
        elif state == "choosing_students_simple":
            # Возврат в главное меню
            await update.message.reply_text(
                "Панель учителя",
                reply_markup=get_teacher_main_keyboard()
            )
            context.user_data.pop("homework_data", None)
            context.user_data["teacher_state"] = "main"
        
        elif state == "choosing_section_for_homework":
            # Возврат к выбору учеников
            await start_homework_creation(update, context)
        
        elif state == "waiting_homework_title":
            # Возврат к выбору раздела
            await update.message.reply_text(
                "Выберите раздел математики:",
                reply_markup=get_sections_keyboard()
            )
            context.user_data["teacher_state"] = "choosing_section_for_homework"
        
        elif state == "waiting_homework_description":
            # Возврат к вводу названия
            await update.message.reply_text(
                "Введите название домашнего задания:",
                reply_markup=get_back_keyboard()
            )
            context.user_data["teacher_state"] = "waiting_homework_title"
        
        elif state == "waiting_homework_files":
            # Возврат к описанию
            await update.message.reply_text(
                "Введите описание задания (или нажмите 'Пропустить'):",
                reply_markup=ReplyKeyboardMarkup([
                    [KeyboardButton("⏭️ Пропустить описание")],
                    [KeyboardButton("« Назад")]
                ], resize_keyboard=True)
            )
            context.user_data["teacher_state"] = "waiting_homework_description"
        
        elif state == "check_menu":
            # Возврат в главное меню
            await update.message.reply_text(
                "Панель учителя",
                reply_markup=get_teacher_main_keyboard()
            )
            context.user_data["teacher_state"] = "main"
        
        elif state == "check_select_student":
            # Возврат в меню проверки
            await check_homework(update, context)
        
        elif state == "check_select_homework":
            # Возврат к выбору ученика
            mode = context.user_data.get("check_homework", {}).get("mode", "new")
            if mode == "new":
                await show_new_submissions(update, context)
            else:
                await show_archive_submissions(update, context)
        
        elif state == "check_grading":
            # Возврат к выбору ДЗ
            await handle_check_student(update, context)
        
        elif state in ["progress_student", "progress_section", "progress_topic", "progress_grade"]:
            # Возврат при заполнении прогресса
            context.user_data.pop("progress_data", None)
            await update.message.reply_text(
                "Панель учителя",
                reply_markup=get_teacher_main_keyboard()
            )
            context.user_data["teacher_state"] = "main"
        
        else:
            # По умолчанию - главное меню
            await update.message.reply_text(
                "Панель учителя",
                reply_markup=get_teacher_main_keyboard()
            )
            context.user_data["teacher_state"] = "main"
        return
    
    # Главное меню учителя
    if text == "👨‍🏫 Выйти из режима учителя":
        await update.message.reply_text(
            "Выход из режима учителя",
            reply_markup=get_main_keyboard(is_teacher=True)
        )
        context.user_data.clear()
    
    elif text == "📤 Загрузить материал":
        # Сразу предлагаем выбрать раздел
        await update.message.reply_text(
            "Выберите раздел математики:",
            reply_markup=get_sections_keyboard()
        )
        context.user_data["teacher_state"] = "choosing_section_for_upload"
    
    elif text == "📋 Создать ДЗ":
        await start_homework_creation(update, context)
    
    elif text == "📝 Заполнить прогресс":
        await start_progress(update, context)
    
    elif text == "👥 Мои ученики":
        await show_students(update, context)
    
    elif text == "📊 Статистика":
        await show_stats(update, context)

    elif text == "🗑 Управление файлами":
        await show_file_management(update, context)
    
    elif text == "✅ Проверить ДЗ":
        await check_homework(update, context)
    
    # Выбор раздела для загрузки
    elif state == "choosing_section_for_upload":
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
    
    elif state == "waiting_video":
        await handle_video_upload(update, context)
    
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
    
    else:
        await update.message.reply_text(
            "Используйте кнопки меню",
            reply_markup=get_teacher_main_keyboard()
        )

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

async def start_homework_creation(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Начать создание домашнего задания"""
    students = db.get_students()
    
    if not students:
        await update.message.reply_text(
            "👥 Пока нет учеников. Сначала ученики должны запустить бота.",
            reply_markup=get_teacher_main_keyboard()
        )
        return
    
    # Показываем список учеников для выбора
    keyboard = []
    for student in students:
        name = student.get('note', student['first_name'])
        keyboard.append([KeyboardButton(f"👤 {name}")])
    
    keyboard.append([KeyboardButton("✅ Готово"), KeyboardButton("« Назад")])
    
    await update.message.reply_text(
        "📋 **Создание домашнего задания**\n\n"
        "Выберите учеников, которым хотите задать ДЗ.\n"
        "Нажимайте на имена, чтобы выбрать. Когда закончите, нажмите '✅ Готово'.",
        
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
        
        # Переходим к выбору раздела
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
    
    # Выбор ученика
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
        # Сразу переходим к загрузке файлов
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
    # Получаем данные
    section = homework_data.get("section", {})
    title = homework_data.get("title")
    description = homework_data.get("description", "")
    
    # Создаем ДЗ в базе
    homework_id = db.create_homework({
        "title": title,
        "description": description,
        "section_id": section.get("id"),
        "section_name": section.get("name"),
        "student_ids": homework_data.get("student_ids", []),
        "created_by": update.effective_user.id,
        "teacher_name": update.effective_user.first_name
    })
    
    # Сохраняем ID задания
    context.user_data["current_homework_id"] = homework_id
    context.user_data["homework_data"]["id"] = homework_id
    
    # Предлагаем загрузить файлы (без Markdown)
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
        # Завершаем создание ДЗ и отправляем уведомления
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
    
    # Если это не текст, а файл - он обработается в handle_document
    await update.message.reply_text(
        "Отправьте файл или нажмите '✅ Завершить'"
    )

async def handle_homework_file_upload(update: Update, context: ContextTypes.DEFAULT_TYPE, homework_id):
    """Загрузка файла для домашнего задания"""
    homework = db.get_homework_by_id(homework_id)
    if not homework:
        await update.message.reply_text("Ошибка: задание не найдено")
        return
    
    # Определяем тип файла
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
        photo = update.message.photo[-1]  # берем самое большое фото
        file_data = {
            "type": "photo",
            "file_id": photo.file_id,
            "file_name": f"photo_{datetime.now().timestamp()}.jpg",
            "file_size": photo.file_size
        }
        file = photo
    
    # Сохраняем файл локально
    try:
        file_obj = await context.bot.get_file(file.file_id)
        section_folder = UPLOADS_DIR / "homework" / homework_id
        section_folder.mkdir(parents=True, exist_ok=True)
        
        file_path = section_folder / file_data.get("file_name", f"file_{datetime.now().timestamp()}")
        await file_obj.download_to_drive(file_path)
        
        file_data["file_path"] = str(file_path)
        
        # Добавляем файл к заданию в БД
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
    
    # Получаем имена учеников для отчета
    students = db.get_students()
    student_names = []
    for student in students:
        if student['id'] in student_ids:
            student_names.append(student.get('note', student['first_name']))
    
    # Формируем сообщение о создании (без Markdown)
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
    
    # Отправляем уведомления ученикам с инлайн-кнопкой
    for student_id in student_ids:
        try:
            # Создаем инлайн-кнопку для ответа
            from telegram import InlineKeyboardButton, InlineKeyboardMarkup
            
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
            
            # Отправляем основное сообщение
            await context.bot.send_message(
                chat_id=student_id,
                text=notification,
                reply_markup=reply_markup
            )
            
            # Отправляем файлы, если есть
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
    
    # Очищаем данные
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
    
    # Ищем выбранную тему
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
        reply_markup=get_topics_for_homework_keyboard(section['id'])
    )

async def handle_content_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка меню контента"""
    text = update.message.text
    section = context.user_data.get("current_section")
    
    if not section:
        await update.message.reply_text(
            "Сначала выберите раздел",
            reply_markup=get_sections_keyboard()
        )
        context.user_data["teacher_state"] = "choosing_section_for_content"
        return
    
    if text == "📤 Загрузить файл":
        await update.message.reply_text(
            f"📤 Загрузка файла для раздела {section['icon']} {section['name']}\n\n"
            f"Выберите категорию:",
            reply_markup=get_teacher_categories_keyboard()
        )
        context.user_data["teacher_state"] = "choosing_category"
        context.user_data["upload_type"] = "file"
    
    elif text == "🔗 Добавить ссылку":
        await update.message.reply_text(
            f"🔗 Добавление ссылки для раздела {section['icon']} {section['name']}\n\n"
            f"Выберите категорию:",
            reply_markup=get_teacher_categories_keyboard()
        )
        context.user_data["teacher_state"] = "choosing_category"
        context.user_data["upload_type"] = "link"
    
    elif text == "📹 Добавить видео":
        await update.message.reply_text(
            f"📹 Добавление видео для раздела {section['icon']} {section['name']}\n\n"
            f"Выберите категорию:",
            reply_markup=get_teacher_categories_keyboard()
        )
        context.user_data["teacher_state"] = "choosing_category"
        context.user_data["upload_type"] = "video"
    
    elif text == "📊 Добавить квиз":
        context.user_data["teacher_state"] = "waiting_quiz"
        context.user_data["upload_data"] = {
            "type": "quiz",
            "section_id": section["id"],
            "section_name": section["name"]
        }
        await update.message.reply_text(
            f"📊 Добавление квиза для раздела {section['icon']} {section['name']}\n\n"
            f"Отправьте данные квиза в формате:\n"
            f"Название | Ссылка | Уровень (5-8, 9, ege_base, ege_profile)\n\n"
            f"Например:\n"
            f"Производные | https://quizlet.com/... | ege_profile",
            reply_markup=get_back_keyboard()
        )
    
    elif text == "« Назад":
        await update.message.reply_text(
            "Панель учителя",
            reply_markup=get_teacher_main_keyboard()
        )
        context.user_data["teacher_state"] = "main"

async def handle_category_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка выбора категории для загрузки"""
    text = update.message.text
    section = context.user_data.get("current_section")
    upload_type = context.user_data.get("upload_type", "file")  # по умолчанию файл
    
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
    from bot.keyboards import get_material_categories
    categories = get_material_categories()
    
    selected_category = None
    for cat in categories:
        if cat["teacher_btn"] == text:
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
        "category_icon": selected_category["icon"],
        "type": upload_type
    }
    
    # Показываем темы для выбора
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
        f"Категория: {selected_category['icon']} {selected_category['name']}\n\n"
        f"Выберите тему:",
        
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
        # Возврат к выбору категории
        await update.message.reply_text(
            "Выберите категорию:",
            reply_markup=get_teacher_categories_keyboard()
        )
        context.user_data["teacher_state"] = "choosing_category"
        return
    
    if text == "⏭️ Загрузить без темы":
        upload_data["topic_id"] = None
        upload_data["topic_name"] = None
        
        # Переходим к загрузке
        await proceed_with_upload(update, context, upload_data)
        return
    
    # Ищем выбранную тему
    topics = db.get_topics_by_section(section["id"])
    selected_topic = None
    
    for topic in topics:
        if topic['name'] in text:
            selected_topic = topic
            break
    
    if not selected_topic:
        await update.message.reply_text(
            "Тема не найдена. Попробуйте еще раз:",
            reply_markup=get_topics_keyboard(section["id"])
        )
        return
    
    upload_data["topic_id"] = selected_topic["id"]
    upload_data["topic_name"] = selected_topic["name"]
    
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
            
            reply_markup=get_back_keyboard()
        )
        context.user_data["teacher_state"] = "waiting_link"
    
    elif upload_type == "video":
        await update.message.reply_text(
            f"📹 **Добавление видео**\n\n"
            f"Раздел: {upload_data.get('section_name')}\n"
            f"Категория: {upload_data.get('category_name')}\n"
            f"{topic_text}\n\n"
            f"Отправьте ссылку на видео:",
            
            reply_markup=get_back_keyboard()
        )
        context.user_data["teacher_state"] = "waiting_video"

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
    
    # Сохраняем файл
    try:
        file = await context.bot.get_file(document.file_id)
        
        # Получаем данные для пути
        section_id = upload_data.get("section_id", "other")
        topic_id = upload_data.get("topic_id")
        category = upload_data.get("category", "other")
        
        # Формируем базовую папку раздела
        section_folder = UPLOADS_DIR / section_id
        section_folder.mkdir(parents=True, exist_ok=True)
        
        # Определяем папку для сохранения в зависимости от наличия темы
        if topic_id:
            # Если тема выбрана
            topic_folder = section_folder / topic_id
            topic_folder.mkdir(parents=True, exist_ok=True)
            file_path = topic_folder / document.file_name
            save_path = file_path
        else:
            # Если тема не выбрана, сохраняем прямо в папку раздела
            # Для полезных файлов создаем отдельную папку useful_files
            if category == "useful_files":
                useful_folder = section_folder / "useful_files"
                useful_folder.mkdir(parents=True, exist_ok=True)
                file_path = useful_folder / document.file_name
                save_path = file_path
            else:
                # Для других категорий без темы - в папку no_topic
                no_topic_folder = section_folder / "no_topic"
                no_topic_folder.mkdir(parents=True, exist_ok=True)
                file_path = no_topic_folder / document.file_name
                save_path = file_path
        
        # Сохраняем файл
        await file.download_to_drive(save_path)
        
        # Сохраняем в БД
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
        
        # Формируем сообщение об успехе
        topic_text = f"\nТема: {upload_data.get('topic_name', 'Без темы')}" 
        
        # Вместо Markdown используем обычный текст
        await update.message.reply_text(
            f"✅ Файл успешно загружен!\n\n"
            f"Название: {document.file_name}\n"
            f"Раздел: {upload_data.get('section_name')}\n"
            f"Категория: {upload_data.get('category_name')}{topic_text}\n"
            f"Размер: {document.file_size / 1024:.1f} КБ",
            reply_markup=get_teacher_main_keyboard()
        )
        
        # Очищаем данные загрузки, но оставляем раздел выбранным
        context.user_data.pop("teacher_state", None)
        context.user_data.pop("upload_data", None)
        context.user_data.pop("upload_type", None)
        
    except Exception as e:
        print(f"Ошибка при загрузке файла: {e}")
        await update.message.reply_text(
            f"❌ Ошибка при загрузке файла: {str(e)}",
            reply_markup=get_back_keyboard()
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
    
    # Группируем по разделам
    sections = {}
    for m in materials:
        section = m.get("section_name", "Без раздела")
        if section not in sections:
            sections[section] = []
        sections[section].append(m)
    
    # Создаем клавиатуру с разделами
    keyboard = []
    for section in sections.keys():
        keyboard.append([KeyboardButton(f"📁 {section}")])
    
    keyboard.append([KeyboardButton("« Назад")])
    
    await update.message.reply_text(
        "🗑 **Управление файлами**\n\n"
        "Выберите раздел, чтобы увидеть файлы:",
        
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
    
    # Ищем выбранный раздел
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
    
    # Показываем файлы в разделе
    materials = sections[selected_section]
    
    # Создаем клавиатуру с файлами
    keyboard = []
    for i, m in enumerate(materials[:10], 1):  # Показываем первые 10
        btn_text = f"{i}. {m.get('title', 'Без названия')[:30]}"
        keyboard.append([KeyboardButton(f"❌ {btn_text}")])
    
    keyboard.append([KeyboardButton("« Назад")])
    
    await update.message.reply_text(
        f"📁 **{selected_section}**\n\n"
        f"Найдено файлов: {len(materials)}\n\n"
        f"Нажмите на файл, чтобы удалить:",
        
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
        # Возвращаемся к выбору раздела
        await show_file_management(update, context)
        return
    
    # Ищем выбранный файл по номеру
    if text.startswith("❌ "):
        file_desc = text[2:].strip()  # Убираем "❌ "
        
        # Ищем файл с таким названием
        for i, m in enumerate(materials):
            btn_text = f"{i+1}. {m.get('title', 'Без названия')[:30]}"
            if btn_text == file_desc:
                # Спрашиваем подтверждение
                context.user_data["file_to_delete"] = m
                
                await update.message.reply_text(
                    f"❓ **Подтверждение удаления**\n\n"
                    f"Файл: {m.get('title')}\n"
                    f"Раздел: {m.get('section_name')}\n"
                    f"Тема: {m.get('topic_name', 'Без темы')}\n\n"
                    f"Вы уверены?",
                    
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
        # Удаляем файл
        deleted = db.delete_material(file_to_delete["id"])
        
        if deleted:
            await update.message.reply_text(
                f"✅ **Файл успешно удален!**\n\n"
                f"{deleted.get('title')}",
                
            )
        else:
            await update.message.reply_text("❌ Ошибка при удалении файла")
        
        # Возвращаемся к управлению файлами
        context.user_data.pop("file_to_delete", None)
        await show_file_management(update, context)
    
    elif text == "❌ Нет, отмена":
        context.user_data.pop("file_to_delete", None)
        await show_file_management(update, context)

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
        "category": upload_data.get("category"),
        "type": "link",
        "url": text,
        "uploaded_by": update.effective_user.id
    }
    
    material_id = db.add_material(material_data)
    
    await update.message.reply_text(
        f"✅ Ссылка успешно сохранена!\n\n"
        f"Раздел: {upload_data.get('section_name')}\n"
        f"Категория: {upload_data.get('category_name')}",
        reply_markup=get_teacher_main_keyboard()
    )
    
    # Очищаем данные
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
        "category": "videos",
        "type": "video",
        "url": text,
        "uploaded_by": update.effective_user.id
    }
    
    material_id = db.add_material(material_data)
    
    await update.message.reply_text(
        f"✅ Видео успешно добавлено!\n\n"
        f"Раздел: {upload_data.get('section_name')}",
        reply_markup=get_teacher_main_keyboard()
    )
    
    # Очищаем данные
    context.user_data.pop("teacher_state", None)
    context.user_data.pop("upload_data", None)
    context.user_data.pop("upload_type", None)

async def handle_quiz_upload(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка добавления квиза"""
    text = update.message.text
    upload_data = context.user_data.get("upload_data", {})
    
    parts = text.split("|")
    if len(parts) == 3:
        title = parts[0].strip()
        url = parts[1].strip()
        level = parts[2].strip()
        
        if not (url.startswith("http://") or url.startswith("https://")):
            await update.message.reply_text(
                "❌ Ссылка должна начинаться с http:// или https://",
                reply_markup=get_back_keyboard()
            )
            return
        
        material_data = {
            "title": title,
            "section_id": upload_data.get("section_id"),
            "section_name": upload_data.get("section_name"),
            "category": "quizzes",
            "type": "quiz",
            "url": url,
            "level": level,
            "uploaded_by": update.effective_user.id
        }
        
        material_id = db.add_material(material_data)
        
        await update.message.reply_text(
            f"✅ Квиз успешно добавлен!\n\n"
            f"Название: {title}\n"
            f"Уровень: {level}\n"
            f"Раздел: {upload_data.get('section_name')}",
            reply_markup=get_teacher_main_keyboard()
        )
        context.user_data.pop("teacher_state", None)
        context.user_data.pop("upload_data", None)
    else:
        await update.message.reply_text(
            "❌ Неверный формат. Используйте:\n"
            "Название | Ссылка | Уровень\n\n"
            "Например:\n"
            "Производные | https://quizlet.com/... | ege_profile",
            reply_markup=get_back_keyboard()
        )

async def show_students(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать список учеников"""
    students = db.get_students()
    
    if not students:
        await update.message.reply_text(
            "👥 Пока нет учеников",
            reply_markup=get_teacher_main_keyboard()
        )
        return
    
    response = "👥 Список учеников:\n\n"
    for i, student in enumerate(students, 1):
        response += f"{i}. {student.get('note', student['first_name'])}\n"
        if student.get('username'):
            response += f"   @{student['username']}\n"
    
    await update.message.reply_text(
        response,
        reply_markup=get_teacher_main_keyboard()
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
    
    for student in students:
        if student.get('note', student['first_name']) in text:
            context.user_data["progress_data"] = {"student_id": student['id']}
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
            
            # Показываем темы для выбранного раздела
            topics = db.get_topics_by_section(section["id"])
            
            if not topics:
                # Если нет тем, просто вводим тему текстом
                await update.message.reply_text(
                    "Введите тему:",
                    reply_markup=get_back_keyboard()
                )
                context.user_data["teacher_state"] = "progress_topic"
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
    context.user_data["progress_data"]["topic"] = update.message.text
    
    # Клавиатура с оценками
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
            f"Ученик: {data.get('student_name', '')}\n"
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

async def show_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать статистику"""
    stats = f"📊 Статистика:\n\n"
    stats += f"👥 Учеников: {len(db.get_students())}\n"
    stats += f"📚 Всего материалов: {len(db.data.get('materials', []))}\n\n"
    
    # Считаем по разделам
    sections = db.get_sections()
    for section in sections:
        section_materials = [m for m in db.data.get('materials', []) if m.get('section_id') == section['id']]
        stats += f"{section['icon']} {section['name']}: {len(section_materials)} материалов\n"
    
    await update.message.reply_text(
        stats,
        reply_markup=get_teacher_main_keyboard()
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

async def show_new_submissions(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать новые (непроверенные) ответы"""
    submissions = db.get_homeworks_with_submissions()
    
    # Фильтруем только непроверенные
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
    
    # Группируем по ученикам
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
    
    # Сохраняем в контекст
    context.user_data["check_homework"] = {
        "students": students_dict,
        "mode": "new",
        "current_student": None,
        "current_submission": None
    }
    
    # Показываем список учеников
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
    
    # Сохраняем ID сообщения, чтобы потом его удалить
    context.user_data["last_menu_message_id"] = sent_message.message_id
    context.user_data["teacher_state"] = "check_select_student"

async def show_archive_submissions(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать архив проверенных ДЗ"""
    submissions = db.get_homeworks_with_submissions()
    
    # Фильтруем только проверенные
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
    
    # Группируем по ученикам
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
    
    # Сохраняем в контекст
    context.user_data["check_homework"] = {
        "students": students_dict,
        "mode": "archive",
        "current_student": None,
        "current_submission": None
    }
    
    # Показываем список учеников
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

async def handle_check_student(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Выбор ученика для проверки/просмотра"""
    text = update.message.text
    check_data = context.user_data.get("check_homework", {})
    students = check_data.get("students", {})
    
    if text == "« Назад":
        # Удаляем предыдущее меню
        last_msg_id = context.user_data.get("last_menu_message_id")
        if last_msg_id:
            try:
                await context.bot.delete_message(
                    chat_id=update.effective_chat.id,
                    message_id=last_msg_id
                )
            except:
                pass
        
        # Возвращаемся в меню проверки
        await check_homework(update, context)
        return
    
    # Ищем выбранного ученика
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
    
    # Показываем список ДЗ этого ученика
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
        # Удаляем предыдущее меню
        last_msg_id = context.user_data.get("last_menu_message_id")
        if last_msg_id:
            try:
                await context.bot.delete_message(
                    chat_id=update.effective_chat.id,
                    message_id=last_msg_id
                )
            except:
                pass
        
        # Возвращаемся к выбору ученика
        if mode == "new":
            await show_new_submissions(update, context)
        else:
            await show_archive_submissions(update, context)
        return
    
    # Ищем выбранное ДЗ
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
        # Для архива просто показываем информацию
        await show_archived_homework(update, context, selected_submission, current_student)
    else:
        # Для новых - показываем файлы и предлагаем оценить
        await show_new_homework_for_grading(update, context, selected_submission, current_student)

async def show_new_homework_for_grading(update: Update, context: ContextTypes.DEFAULT_TYPE, submission, student):
    """Показать новое ДЗ для выставления оценки"""
    # Получаем все файлы ответа
    answers = db.get_student_submissions(
        submission["homework_id"], 
        student["id"]
    )
    
    # Сохраняем текущую проверку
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
    
    # Клавиатура с оценками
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
    
    # Показываем файлы ответа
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
    
    # Возвращаемся в меню
    await update.message.reply_text(
        "Выберите действие:",
        reply_markup=get_back_keyboard()
    )

async def handle_check_homework(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Выбор конкретного ДЗ для проверки"""
    text = update.message.text
    check_data = context.user_data.get("check_homework", {})
    current_student = check_data.get("current_student", {})
    students = check_data.get("students", {})
    
    if text == "« Назад":
        # Возвращаемся к выбору ученика
        await check_homework(update, context)
        return
    
    # Ищем выбранное ДЗ
    student_data = students.get(current_student["id"])
    selected_submission = None
    
    for sub in student_data["submissions"]:
        if sub['homework_title'] in text:
            selected_submission = sub
            break
    
    if not selected_submission:
        await update.message.reply_text("Домашнее задание не найдено")
        return
    
    # Получаем все файлы ответа
    answers = db.get_student_submissions(
        selected_submission["homework_id"], 
        current_student["id"]
    )
    
    # Сохраняем текущую проверку
    check_data["current_submission"] = {
        "homework_id": selected_submission["homework_id"],
        "homework_title": selected_submission["homework_title"],
        "answers": answers
    }
    
    # Отправляем файлы учителю
    await update.message.reply_text(
        f"📋 **Проверка: {selected_submission['homework_title']}**\n\n"
        f"Ученик: {current_student['name']}\n"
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
    
    # Клавиатура с оценками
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

async def handle_check_grading(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Выставление оценки за ДЗ"""
    text = update.message.text
    check_data = context.user_data.get("check_homework", {})
    current_student = check_data.get("current_student", {})
    current_submission = check_data.get("current_submission", {})
    
    if text == "« Назад":
        # Возвращаемся к выбору ДЗ
        await handle_check_student(update, context)
        return
    
    if text == "✅ Поставить оценку":
        grade = context.user_data.get("current_grade")
        if not grade:
            await update.message.reply_text("Сначала выберите оценку!")
            return
        
        # Сохраняем оценку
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
        
        # Очищаем данные
        context.user_data.pop("check_homework", None)
        context.user_data.pop("current_grade", None)
        context.user_data["teacher_state"] = "main"
        return
    
    # Если выбрана оценка
    if text in ["5", "4", "3", "2"]:
        context.user_data["current_grade"] = text
        await update.message.reply_text(
            f"Оценка {text} выбрана. Нажмите '✅ Поставить оценку' для подтверждения."
        )