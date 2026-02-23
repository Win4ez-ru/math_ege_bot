from telegram import Update, KeyboardButton, ReplyKeyboardMarkup
from telegram.ext import ContextTypes
from database.db_manager import db
from bot.keyboards import (
    get_main_keyboard, get_back_keyboard, get_sections_keyboard,
    get_student_categories_keyboard, get_school_classes_keyboard,
    get_quiz_levels_keyboard, get_files_inline_keyboard,
    get_quizzes_inline_keyboard, get_videos_inline_keyboard,
    get_topics_keyboard, get_material_categories  # добавляем эту функцию
)

async def handle_student_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка сообщений от ученика"""
    text = update.message.text
    user_id = update.effective_user.id
    
    state = context.user_data.get("student_state", "main")
    
    print(f"👨‍🎓 Режим ученика, состояние: {state}, текст: {text}")
    
    # Главное меню
    if text == "📚 Разделы математики":
        await update.message.reply_text(
            "Выберите раздел:",
            reply_markup=get_sections_keyboard()
        )
        context.user_data["student_state"] = "choosing_section"
    
    elif text == "📋 Мои ДЗ":
        await show_homework(update, context)
    
    elif text == "📊 Мой прогресс":
        await show_progress(update, context)
    
    elif text == "« Назад":
        is_teacher = db.is_admin(user_id)
        await update.message.reply_text(
            "Главное меню",
            reply_markup=get_main_keyboard(is_teacher=is_teacher)
        )
        context.user_data["student_state"] = "main"
    
    # Выбор раздела
    elif state == "choosing_section":
        await handle_section_choice(update, context)
    
    # Категории материалов
    elif state == "showing_categories":
        await handle_category_choice(update, context)
    
    # Выбор части для ЕГЭ Профиль
    elif state == "choosing_part":
        await handle_part_choice(update, context)
    
    # Выбор темы
    elif state == "choosing_topic":
        await handle_topic_choice(update, context)
    
    # Выбор класса для школьной программы
    elif state == "choosing_class":
        await handle_class_choice(update, context)
    
    # Выбор уровня квизов
    elif state == "choosing_quiz_level":
        await handle_quiz_level_choice(update, context)
    
    elif state == "homework_menu":
        if text.startswith("📌 Активные ДЗ"):
            await show_active_homework(update, context)
        elif text.startswith("✅ Проверенные ДЗ"):
            await show_graded_homework(update, context)
        elif text == "« Назад":
            is_teacher = db.is_admin(user_id)
            await update.message.reply_text(
                "Главное меню",
                reply_markup=get_main_keyboard(is_teacher=is_teacher)
            )
            context.user_data["student_state"] = "main"

    elif state == "choosing_topic_for_theory":
        await handle_topic_material_choice(update, context)
    elif state == "choosing_topic_for_tasks":
        await handle_topic_material_choice(update, context)
    elif state == "choosing_topic_for_quizzes":
        await handle_topic_material_choice(update, context)
    elif state == "choosing_topic_for_videos":
        await handle_topic_material_choice(update, context)
    elif state == "choosing_topic_for_cheatsheets":
        await handle_topic_material_choice(update, context)
    
    else:
        is_teacher = db.is_admin(user_id)
        await update.message.reply_text(
            "Главное меню",
            reply_markup=get_main_keyboard(is_teacher=is_teacher)
        )
        context.user_data["student_state"] = "main"

async def handle_section_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка выбора раздела математики"""
    text = update.message.text
    sections = db.get_sections()
    
    for section in sections:
        if section['icon'] in text:
            context.user_data["current_section"] = section
            
            # Для всех разделов показываем одинаковые категории
            await update.message.reply_text(
                f"{section['icon']} {section['name']}\n\n"
                f"{section['description']}\n\n"
                f"Выберите категорию материалов:",
                reply_markup=get_student_categories_keyboard()
            )
            context.user_data["student_state"] = "showing_categories"
            return
    
    await update.message.reply_text(
        "Раздел не найден. Попробуйте еще раз:",
        reply_markup=get_sections_keyboard()
    )

async def handle_category_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка выбора категории материалов"""
    text = update.message.text
    section = context.user_data.get("current_section")
    
    if not section:
        return
    
    section_id = section["id"]
    
    # Определяем выбранную категорию по тексту кнопки
    categories = get_material_categories()
    selected_category = None
    
    for cat in categories:
        if cat["student_btn"] == text:
            selected_category = cat
            break
    
    if not selected_category:
        if text == "« Назад":
            await update.message.reply_text(
                "Выберите раздел:",
                reply_markup=get_sections_keyboard()
            )
            context.user_data["student_state"] = "choosing_section"
        return
    
    # Сохраняем выбранную категорию
    context.user_data["current_category"] = selected_category
    
    # ОСОБАЯ ОБРАБОТКА: Для "Полезные файлы" показываем сразу все файлы без выбора темы
    if selected_category["id"] == "useful_files":
        # Ищем все полезные файлы в этом разделе
        materials = []
        for m in db.data.get("materials", []):
            if (m.get("section_id") == section["id"] and 
                m.get("category") == "useful_files"):
                materials.append(m)
        
        if not materials:
            await update.message.reply_text(
                f"📂 Пока нет полезных файлов в разделе {section['name']}",
                reply_markup=get_back_keyboard()
            )
            return
        
        # Показываем все файлы сразу
        await update.message.reply_text(
            f"{selected_category['icon']} **{selected_category['name']}**\n"
            f"Раздел: {section['name']}\n\n"
            f"Найдено файлов: {len(materials)}",
            
            reply_markup=get_files_inline_keyboard(
                materials, 
                f"{section['id']}_useful", 
                f"back_{section['id']}_useful"
            )
        )
        return
    
    # Для остальных категорий - показываем темы
    topics = db.get_topics_by_section(section_id)
    
    if not topics:
        await update.message.reply_text(
            f"📚 В разделе {section['name']} пока нет тем",
            reply_markup=get_back_keyboard()
        )
        return
    
    await update.message.reply_text(
        f"{selected_category['icon']} **{selected_category['name']}**\n"
        f"Раздел: {section['name']}\n\n"
        f"Выберите тему:",
        
        reply_markup=get_topics_keyboard(section_id)
    )
    
    # Запоминаем, для какой категории выбираем тему
    context.user_data["student_state"] = f"choosing_topic_for_{selected_category['id']}"

async def handle_topic_material_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка выбора темы для материалов"""
    text = update.message.text
    section = context.user_data.get("current_section")
    category = context.user_data.get("current_category")
    
    if not section or not category:
        return
    
    if text == "« Назад":
        # Возвращаемся к выбору категории
        await update.message.reply_text(
            f"{section['icon']} {section['name']}\n\n"
            f"Выберите категорию материалов:",
            reply_markup=get_student_categories_keyboard()
        )
        context.user_data["student_state"] = "showing_categories"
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
    
    # Ищем материалы по разделу, категории и теме
    materials = []
    for m in db.data.get("materials", []):
        if (m.get("section_id") == section["id"] and 
            m.get("category") == category["id"] and 
            m.get("topic_id") == selected_topic["id"]):
            materials.append(m)
    
    if not materials:
        await update.message.reply_text(
            f"📂 Пока нет материалов по теме '{selected_topic['name']}'",
            reply_markup=get_topics_keyboard(section["id"])
        )
        return
    
    # Показываем материалы
    await update.message.reply_text(
        f"{category['icon']} **{category['name']}**\n"
        f"Раздел: {section['name']}\n"
        f"Тема: {selected_topic['name']}\n\n"
        f"Найдено материалов: {len(materials)}",
        
        reply_markup=get_files_inline_keyboard(materials, f"{section['id']}_{selected_topic['id']}", f"back_{section['id']}_{selected_topic['id']}")
    )

async def handle_class_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка выбора класса для школьной программы"""
    text = update.message.text
    
    # Определяем класс из текста
    class_map = {
        "5": "5",
        "6": "6",
        "7": "7",
        "8": "8",
        "9": "9",
        "10": "10",
        "11": "11"
    }
    
    selected_class = None
    for key, value in class_map.items():
        if key in text:
            selected_class = value
            break
    
    if selected_class:
        materials = db.get_materials_by_category("school_program", f"class_{selected_class}")
        await show_materials(update, context, materials, f"{selected_class} класс")
    else:
        await update.message.reply_text(
            "Выберите класс:",
            reply_markup=get_school_classes_keyboard()
        )

async def handle_quiz_level_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка выбора уровня квизов"""
    text = update.message.text
    section = context.user_data.get("current_section")
    
    if not section:
        return
    
    # Определяем уровень
    if "5-8" in text:
        level = "5-8"
    elif "9" in text:
        level = "9"
    elif "База" in text:
        level = "ege_base"
    elif "Профиль" in text:
        level = "ege_profile"
    else:
        return
    
    quizzes = db.get_materials_by_category("quizzes", f"{section['id']}_{level}")
    
    if quizzes:
        await update.message.reply_text(
            f"📊 Квизы по {section['name']} (уровень {level}):\n\n"
            f"Перед началом скачайте приложение Quizlet 😊",
            reply_markup=get_quizzes_inline_keyboard(quizzes, level)
        )
    else:
        await update.message.reply_text(
            f"Пока нет квизов для этого уровня",
            reply_markup=get_back_keyboard()
        )

async def show_materials(update: Update, context: ContextTypes.DEFAULT_TYPE, materials, title):
    """Показать список материалов"""
    if not materials:
        await update.message.reply_text(
            f"📂 В этой категории пока нет материалов",
            reply_markup=get_back_keyboard()
        )
        return
    
    await update.message.reply_text(
        f"📂 {title}:\n\nНайдено материалов: {len(materials)}",
        reply_markup=get_files_inline_keyboard(materials, title, f"back_{title}")
    )

async def show_homework(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать меню домашних заданий для ученика"""
    user_id = update.effective_user.id
    homework_list = db.get_homework_for_student(user_id)
    
    if not homework_list:
        await update.message.reply_text(
            "📋 У вас пока нет домашних заданий",
            reply_markup=get_back_keyboard()
        )
        return
    
    # Разделяем на активные и проверенные
    active_hw = []
    graded_hw = []
    
    for hw in homework_list:
        if hw.get("graded") and hw["graded"].get(str(user_id)):
            graded_hw.append(hw)
        else:
            active_hw.append(hw)
    
    # Создаем клавиатуру с категориями
    keyboard = []
    
    if active_hw:
        keyboard.append([KeyboardButton(f"📌 Активные ДЗ ({len(active_hw)})")])
    
    if graded_hw:
        keyboard.append([KeyboardButton(f"✅ Проверенные ДЗ ({len(graded_hw)})")])
    
    keyboard.append([KeyboardButton("« Назад")])
    
    await update.message.reply_text(
        "📋 **Ваши домашние задания**\n\n"
        "Выберите категорию:",
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    
    context.user_data["homework_menu"] = {
        "active": active_hw,
        "graded": graded_hw
    }
    context.user_data["student_state"] = "homework_menu"

async def show_active_homework(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать активные ДЗ"""
    menu_data = context.user_data.get("homework_menu", {})
    active_hw = menu_data.get("active", [])
    
    if not active_hw:
        await update.message.reply_text(
            "📋 У вас нет активных домашних заданий",
            reply_markup=get_back_keyboard()
        )
        return
    
    await update.message.reply_text(
        f"📌 **Активные ДЗ** ({len(active_hw)})",
        parse_mode="Markdown"
    )
    
    for hw in active_hw:
        # Формируем сообщение для каждого ДЗ
        message = (
            f"📌 **{hw.get('title')}**\n"
            f"📚 Раздел: {hw.get('section_name')}\n"
            f"📅 От: {hw.get('created_at', '')[:10]}\n"
        )
        
        if hw.get('description'):
            message += f"📝 Описание: {hw.get('description')}\n"
        
        files_count = len(hw.get('files', []))
        if files_count:
            message += f"📎 {files_count} файлов\n"
        
        # Создаем инлайн-кнопку для ответа
        from telegram import InlineKeyboardButton, InlineKeyboardMarkup
        
        reply_button = InlineKeyboardButton(
            "📤 Отправить ответ", 
            callback_data=f"answer_hw_{hw.get('id')}"
        )
        reply_markup = InlineKeyboardMarkup([[reply_button]])
        
        # Отправляем сообщение с ДЗ
        await update.message.reply_text(
            message,
            reply_markup=reply_markup,
            parse_mode="Markdown"
        )
        
        # Отправляем файлы, прикрепленные к заданию
        for file in hw.get('files', []):
            try:
                if file.get("type") == "document":
                    await update.message.reply_document(
                        document=file["file_id"],
                        caption=f"📎 Файл к заданию"
                    )
                elif file.get("type") == "photo":
                    await update.message.reply_photo(
                        photo=file["file_id"],
                        caption=f"📎 Фото к заданию"
                    )
            except Exception as e:
                print(f"Не удалось отправить файл: {e}")
    
    await update.message.reply_text(
        "Выберите действие:",
        reply_markup=get_back_keyboard()
    )

async def show_graded_homework(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать проверенные ДЗ с оценками"""
    user_id = update.effective_user.id
    menu_data = context.user_data.get("homework_menu", {})
    graded_hw = menu_data.get("graded", [])
    
    if not graded_hw:
        await update.message.reply_text(
            "📋 У вас нет проверенных домашних заданий",
            reply_markup=get_back_keyboard()
        )
        return
    
    await update.message.reply_text(
        f"✅ **Проверенные ДЗ** ({len(graded_hw)})",
        parse_mode="Markdown"
    )
    
    for hw in graded_hw:
        grade_info = hw.get("graded", {}).get(str(user_id), {})
        grade = grade_info.get("grade", "?")
        
        message = (
            f"📌 **{hw.get('title')}**\n"
            f"📚 Раздел: {hw.get('section_name')}\n"
            f"📅 От: {hw.get('created_at', '')[:10]}\n"
            f"⭐ **Оценка: {grade}**\n"
        )
        
        if grade_info.get("comment"):
            message += f"📝 Комментарий: {grade_info.get('comment')}\n"
        
        # Создаем инлайн-кнопку для просмотра
        from telegram import InlineKeyboardButton, InlineKeyboardMarkup
        
        view_button = InlineKeyboardButton(
            "👁️ Просмотреть", 
            callback_data=f"view_hw_{hw.get('id')}"
        )
        reply_markup = InlineKeyboardMarkup([[view_button]])
        
        await update.message.reply_text(
            message,
            reply_markup=reply_markup,
            parse_mode="Markdown"
        )
    
    await update.message.reply_text(
        "Выберите действие:",
        reply_markup=get_back_keyboard()
    )

async def show_progress(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показать прогресс"""
    user_id = update.effective_user.id
    progress = db.get_student_progress(user_id)
    
    if not progress:
        await update.message.reply_text(
            "📊 У вас пока нет записей о прогрессе",
            reply_markup=get_back_keyboard()
        )
        return
    
    sections = {s["id"]: s["name"] for s in db.get_sections()}
    
    response = "📊 Ваш прогресс:\n\n"
    for record in progress[-10:]:
        section_name = sections.get(record["section_id"], "Математика")
        response += f"• {section_name}: {record['topic']} - {record['grade']}\n"
        response += f"  {record['date'][:10]}\n\n"
    
    await update.message.reply_text(response, reply_markup=get_back_keyboard())
    