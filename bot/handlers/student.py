from telegram import Update, KeyboardButton, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from database.db_manager import db
from bot.keyboards import (
    get_main_keyboard, get_back_keyboard, get_sections_keyboard,
    get_student_categories_keyboard, get_topics_keyboard,
    get_files_inline_keyboard, get_quiz_section_menu,
    get_quiz_category_topics_keyboard, get_school_topic_keyboard
)
from bot.handlers import quiz_player
from config.settings import FLYMEET_SLOT_LINK
from config.section_configs import get_section_config
import os
import logging

logger = logging.getLogger(__name__)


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

    elif text == "📅 Записаться на занятие":
        await handle_booking(update, context)
    
    elif text == "« Назад":
        is_teacher = db.is_admin(user_id)
        await update.message.reply_text(
            "Главное меню",
            reply_markup=get_main_keyboard(is_teacher=is_teacher)
        )
        context.user_data["student_state"] = "main"
        context.user_data.pop("current_section", None)
        context.user_data.pop("current_category", None)
    
    # Выбор раздела
    elif state == "choosing_section":
        await handle_section_choice(update, context)
    
    # Категории материалов
    elif state == "showing_categories":
        await handle_category_choice(update, context)
    
    # Карточки с задачами - разные подсостояния
    elif state == "quiz_main_menu":
        await handle_quiz_main_menu(update, context)
    
    elif state == "quiz_category_topics":
        await handle_quiz_category_topics(update, context)
    
    elif state == "quiz_school_category":
        await handle_quiz_school_category(update, context)
    
    elif state == "quiz_topic":
        await handle_quiz_topic(update, context)
    
    # Выбор темы для обычных материалов
    elif state.startswith("choosing_topic_for_"):
        await handle_topic_material_choice(update, context)
    
    elif state == "homework_menu":
        await handle_homework_menu(update, context)
    
    else:
        is_teacher = db.is_admin(user_id)
        await update.message.reply_text(
            "Главное меню",
            reply_markup=get_main_keyboard(is_teacher=is_teacher)
        )
        context.user_data["student_state"] = "main"


async def handle_booking(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка записи на занятие через FlyMeet"""
    keyboard = [[InlineKeyboardButton("📅 Выбрать время", url=FLYMEET_SLOT_LINK)]]
    reply_markup = InlineKeyboardMarkup(keyboard)
    
    await update.message.reply_text(
        "📅 **Запись на индивидуальное занятие**\n\n"
        "Нажмите кнопку ниже, чтобы открыть моё расписание и выбрать удобное время.\n\n"
        "💡 Вы сможете:\n"
        "• Увидеть все свободные окна\n"
        "• Выбрать подходящее время\n"
        "• Автоматически получить напоминание\n\n"
        "После записи я свяжусь с вами для подтверждения!",
        parse_mode="Markdown",
        reply_markup=reply_markup
    )


async def handle_section_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка выбора раздела математики"""
    text = update.message.text
    sections = db.get_sections()
    
    for section in sections:
        if section['icon'] in text:
            context.user_data["current_section"] = section
            context.user_data["section_id"] = section["id"]
            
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
    
    logger.info(f"handle_category_choice: text={text}, section={section['id'] if section else None}")
    
    if not section:
        return
    
    # Обработка кнопки "Карточки с задачами"
    if text == "📝 Карточки с задачами":
        context.user_data["current_category"] = {"id": "quiz_cards", "name": "Карточки с задачами", "icon": "📝"}
        
        await update.message.reply_text(
            f"📝 **Карточки с задачами**\n"
            f"Раздел: {section['name']}\n\n"
            f"Выберите тему:",
            parse_mode="Markdown",
            reply_markup=get_quiz_section_menu(section["id"])
        )
        context.user_data["student_state"] = "quiz_main_menu"
        return
    
    # Определяем выбранную категорию по тексту кнопки
    categories = [
        {"id": "theory", "name": "Теория по темам", "icon": "📖", "btn": "📖 Теория по темам"},
        {"id": "tasks", "name": "Сборники задач", "icon": "📚", "btn": "📚 Сборники задач"},
        {"id": "useful_files", "name": "Полезные файлы", "icon": "📂", "btn": "📂 Полезные файлы"},
    ]
    
    selected_category = None
    for cat in categories:
        if cat["btn"] == text:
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
        
        await update.message.reply_text(
            f"{selected_category['icon']} **{selected_category['name']}**\n"
            f"Раздел: {section['name']}\n\n"
            f"Найдено файлов: {len(materials)}",
            parse_mode="Markdown",
            reply_markup=get_files_inline_keyboard(
                materials, 
                f"{section['id']}_useful"
            )
        )
        return

    # ОСОБАЯ ОБРАБОТКА: Для "Сборники задач" показываем все файлы без выбора темы
    if selected_category["id"] == "tasks":
        materials = []
        for m in db.data.get("materials", []):
            if (m.get("section_id") == section["id"] and 
                m.get("category") == "tasks"):
                materials.append(m)
        
        if not materials:
            await update.message.reply_text(
                f"📚 Пока нет сборников задач в разделе {section['name']}",
                reply_markup=get_back_keyboard()
            )
            return
        
        await update.message.reply_text(
            f"{selected_category['icon']} **{selected_category['name']}**\n"
            f"Раздел: {section['name']}\n\n"
            f"Найдено файлов: {len(materials)}",
            parse_mode="Markdown",
            reply_markup=get_files_inline_keyboard(
                materials, 
                f"{section['id']}_tasks"
            )
        )
        return
    
    # Для остальных категорий - показываем темы
    topics = db.get_topics_by_section(section["id"])
    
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
        parse_mode="Markdown",
        reply_markup=get_topics_keyboard(section["id"])
    )
    
    context.user_data["student_state"] = f"choosing_topic_for_{selected_category['id']}"


async def handle_topic_material_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка выбора темы для материалов"""
    text = update.message.text
    section = context.user_data.get("current_section")
    category = context.user_data.get("current_category")
    
    if not section or not category:
        return
    
    if text == "« Назад":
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
    back_data = f"{section['id']}_{selected_topic['id']}"
    
    await update.message.reply_text(
        f"{category['icon']} **{category['name']}**\n"
        f"Раздел: {section['name']}\n"
        f"Тема: {selected_topic['name']}\n\n"
        f"Найдено материалов: {len(materials)}",
        parse_mode="Markdown",
        reply_markup=get_files_inline_keyboard(materials, back_data)
    )


async def handle_quiz_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка главного меню карточек с задачами"""
    text = update.message.text
    section = context.user_data.get("current_section")
    section_id = section["id"] if section else None
    
    if not section:
        return
    
    if text == "« Назад":
        await update.message.reply_text(
            f"{section['icon']} {section['name']}\n\n"
            f"Выберите категорию материалов:",
            reply_markup=get_student_categories_keyboard()
        )
        context.user_data["student_state"] = "showing_categories"
        return
    
    if section_id == "ege_profile":
        await handle_ege_profile_quiz(update, context, text)
    
    elif section_id == "ege_base":
        if text in ["🔢 Арифметика и вычисления", "📐 Геометрия"]:
            category_name = text
            context.user_data["quiz_category"] = category_name
            
            config = get_section_config(section_id)
            quiz_config = config.get("quiz_config", {})
            categories = quiz_config.get("categories", [])
            
            for cat in categories:
                if cat["name"] == category_name:
                    topics = cat.get("topics", [])
                    keyboard = []
                    row = []
                    for topic in topics:
                        row.append(KeyboardButton(topic["name"]))
                        if len(row) == 2:
                            keyboard.append(row)
                            row = []
                    if row:
                        keyboard.append(row)
                    keyboard.append([KeyboardButton("« Назад")])
                    
                    await update.message.reply_text(
                        f"{text}\n\nВыберите тему:",
                        parse_mode="Markdown",
                        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
                    )
                    context.user_data["student_state"] = "quiz_category_topics"
                    return
    
    elif section_id == "school":
        if text in ["5️⃣6️⃣ 5-6 классы", "7️⃣8️⃣ 7-8 классы"]:
            context.user_data["quiz_class"] = text
            
            keyboard = [
                [KeyboardButton("🔢 Алгебра")],
                [KeyboardButton("📐 Геометрия")],
                [KeyboardButton("« Назад")]
            ]
            
            await update.message.reply_text(
                f"{text}\n\nВыберите категорию:",
                parse_mode="Markdown",
                reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
            )
            context.user_data["student_state"] = "quiz_school_category"
    
    elif section_id == "oge":
        config = get_section_config(section_id)
        quiz_config = config.get("quiz_config", {})
        topics = quiz_config.get("topics", [])
        
        for topic in topics:
            if text == topic["name"]:
                await quiz_player.start_quiz(update, context, section_id, topic["id"])
                return


async def handle_ege_profile_quiz(update: Update, context: ContextTypes.DEFAULT_TYPE, text):
    """Обработка квизов для ЕГЭ Профиль"""
    section = context.user_data.get("current_section")
    
    if text == "1️⃣ Первая часть (задания 1-12)":
        await update.message.reply_text(
            "1️⃣ **Первая часть ЕГЭ Профиль**\n\n"
            "Выберите задание:",
            parse_mode="Markdown",
            reply_markup=get_quiz_category_topics_keyboard("ege_profile", "first_part")
        )
        context.user_data["quiz_category"] = "first_part"
        context.user_data["student_state"] = "quiz_category_topics"
        return
    
    topic_map = {
        "📈 Графики функций": "quiz_graphs",
        "📐 Тригонометрия": "quiz_trigonometry",
        "📏 Планиметрия": "quiz_planimetry",
        "🧊 Стереометрия": "quiz_stereometry",
    }
    
    if text in topic_map:
        topic_id = topic_map[text]
        await quiz_player.start_quiz(update, context, section["id"], topic_id)


async def handle_quiz_category_topics(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка выбора темы из категории"""
    text = update.message.text
    section = context.user_data.get("current_section")
    section_id = section["id"] if section else None
    quiz_category = context.user_data.get("quiz_category")
    
    if not section:
        return
    
    if text == "« Назад":
        await update.message.reply_text(
            f"📝 **Карточки с задачами**\n"
            f"Раздел: {section['name']}\n\n"
            f"Выберите тему:",
            parse_mode="Markdown",
            reply_markup=get_quiz_section_menu(section_id)
        )
        context.user_data["student_state"] = "quiz_main_menu"
        return
    
    topic_id = None
    
    if section_id == "ege_profile" and quiz_category == "first_part":
        first_part_map = {
            "1️⃣ Задание 1 (Планиметрия)": "quiz_part1_1",
            "2️⃣ Задание 2 (Векторы)": "quiz_part1_2",
            "3️⃣ Задание 3 (Стереометрия)": "quiz_part1_3",
            "4️⃣ Задание 4-5 (Вероятность)": "quiz_part1_4",
            "5️⃣ Задание 6 (Уравнения)": "quiz_part1_6",
            "6️⃣ Задание 7 (Вычисления)": "quiz_part1_7",
            "7️⃣ Задание 8 (Производная)": "quiz_part1_8",
            "8️⃣ Задание 9-10 (Текстовые)": "quiz_part1_9",
            "9️⃣ Задание 11 (Графики)": "quiz_part1_11",
            "🔟 Задание 12 (Производная)": "quiz_part1_12",
        }
        topic_id = first_part_map.get(text)
    
    elif section_id == "ege_base":
        config = get_section_config(section_id)
        quiz_config = config.get("quiz_config", {})
        categories = quiz_config.get("categories", [])
        
        for cat in categories:
            if cat["name"] == quiz_category:
                for topic in cat.get("topics", []):
                    if topic["name"] in text:
                        topic_id = topic["id"]
                        break
    
    if topic_id:
        await quiz_player.start_quiz(update, context, section_id, topic_id)
    else:
        await update.message.reply_text("Тема не найдена")


async def handle_quiz_school_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка выбора категории для школьной программы"""
    text = update.message.text
    section = context.user_data.get("current_section")
    quiz_class = context.user_data.get("quiz_class")
    
    if not section:
        return
    
    if text == "« Назад":
        await update.message.reply_text(
            f"📝 **Карточки с задачами**\n"
            f"Раздел: {section['name']}\n\n"
            f"Выберите класс:",
            parse_mode="Markdown",
            reply_markup=get_quiz_section_menu(section["id"])
        )
        context.user_data["student_state"] = "quiz_main_menu"
        return
    
    category_name = text[2:] if len(text) > 2 else text
    
    # Определяем ID темы
    if "5-6" in quiz_class:
        if category_name == "Алгебра":
            topic_id = "school_5_6_algebra"
        else:
            topic_id = "school_5_6_geometry"
    else:  # 7-8 классы
        if category_name == "Алгебра":
            topic_id = "school_7_8_algebra"
        else:
            topic_id = "school_7_8_geometry"
    
    await quiz_player.start_quiz(update, context, section["id"], topic_id)

async def handle_quiz_topic(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка выбора конкретной темы для школы"""
    text = update.message.text
    section = context.user_data.get("current_section")
    section_id = section["id"] if section else None
    quiz_class = context.user_data.get("quiz_class")
    quiz_category = context.user_data.get("quiz_school_category")
    
    if not section:
        return
    
    if text == "« Назад":
        await update.message.reply_text(
            f"{quiz_class}\n\nВыберите категорию:",
            parse_mode="Markdown",
            reply_markup=get_quiz_category_topics_keyboard(section_id, quiz_class)
        )
        context.user_data["student_state"] = "quiz_school_category"
        return
    
    config = get_section_config(section_id)
    quiz_config = config.get("quiz_config", {})
    classes = quiz_config.get("classes", [])
    
    topic_id = None
    for cls in classes:
        if cls["name"] == quiz_class:
            for cat in cls.get("categories", []):
                if cat["name"] == quiz_category:
                    for topic in cat.get("topics", []):
                        if topic["name"] in text:
                            topic_id = topic["id"]
                            break
    
    if topic_id:
        await quiz_player.start_quiz(update, context, section_id, topic_id)
    else:
        await update.message.reply_text("Тема не найдена")


async def handle_homework_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка меню домашних заданий"""
    text = update.message.text
    
    if text.startswith("📌 Активные ДЗ"):
        await show_active_homework(update, context)
    elif text.startswith("✅ Проверенные ДЗ"):
        await show_graded_homework(update, context)
    elif text == "« Назад":
        user_id = update.effective_user.id
        is_teacher = db.is_admin(user_id)
        await update.message.reply_text(
            "Главное меню",
            reply_markup=get_main_keyboard(is_teacher=is_teacher)
        )
        context.user_data["student_state"] = "main"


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
    
    active_hw = []
    graded_hw = []
    
    for hw in homework_list:
        if hw.get("graded") and hw["graded"].get(str(user_id)):
            graded_hw.append(hw)
        else:
            active_hw.append(hw)
    
    from bot.keyboards import get_homework_menu_keyboard
    await update.message.reply_text(
        "📋 **Ваши домашние задания**\n\n"
        "Выберите категорию:",
        parse_mode="Markdown",
        reply_markup=get_homework_menu_keyboard(len(active_hw), len(graded_hw))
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
        
        reply_button = InlineKeyboardButton(
            "📤 Отправить ответ", 
            callback_data=f"answer_hw_{hw.get('id')}"
        )
        reply_markup = InlineKeyboardMarkup([[reply_button]])
        
        await update.message.reply_text(
            message,
            reply_markup=reply_markup,
            parse_mode="Markdown"
        )
        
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
    """Показать прогресс или ссылку на Google Sheet"""
    user_id = update.effective_user.id
    
    # Проверяем, есть ли у ученика ссылка на Google Sheet
    sheet_url = db.get_student_sheet(user_id)
    
    if sheet_url:
        # Если есть ссылка, показываем её с красивой кнопкой
        keyboard = [[InlineKeyboardButton("📊 Открыть таблицу успеваемости", url=sheet_url)]]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            "📊 **Ваша персональная таблица успеваемости**\n\n"
            "Здесь вы найдете:\n"
            "• Ссылки на доску и телемост\n"
            "• Материалы и статус их изучения\n"
            "• Расписание занятий\n"
            "• Домашние задания и оценки\n\n"
            "Нажмите кнопку ниже, чтобы открыть:",
            parse_mode="Markdown",
            reply_markup=reply_markup
        )
    else:
        # Если нет ссылки, показываем обычный прогресс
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

async def handle_download(update: Update, context: ContextTypes.DEFAULT_TYPE, material_id):
    """Обработка скачивания файла"""
    query = update.callback_query
    
    print(f"📥 Скачивание материала {material_id}")
    
    material = None
    for m in db.data.get("materials", []):
        if m["id"] == material_id:
            material = m
            break
    
    if not material:
        await query.answer("❌ Файл не найден")
        await query.message.reply_text("❌ Файл не найден")
        return
    
    db.increment_downloads(material_id)
    
    try:
        if material.get("type") == "file":
            if material.get("file_id"):
                await query.answer("📥 Загружаю файл...")
                await query.message.reply_document(
                    document=material["file_id"],
                    caption=f"📎 {material.get('title', 'Файл')}"
                )
            else:
                file_path = material.get("file_path")
                if file_path and os.path.exists(file_path):
                    await query.answer("📥 Загружаю файл...")
                    with open(file_path, 'rb') as f:
                        await query.message.reply_document(
                            document=f,
                            caption=f"📎 {material.get('title', 'Файл')}"
                        )
                else:
                    await query.answer("❌ Файл не найден на сервере")
        
        elif material.get("type") == "link":
            await query.answer("🔗 Открываю ссылку...")
            await query.message.reply_text(
                f"🔗 **{material.get('title')}**\n\n{material.get('url')}",
                parse_mode="Markdown"
            )
        
        else:
            await query.answer("❌ Неподдерживаемый тип материала")
            
    except Exception as e:
        print(f"Ошибка при отправке файла: {e}")
        await query.answer(f"❌ Ошибка: {str(e)[:50]}")
        await query.message.reply_text(f"❌ Ошибка при загрузке: {str(e)}")
