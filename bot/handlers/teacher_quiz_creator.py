"""
Обработчик создания квизов для учителя с базой ответов
"""

import random
from telegram import Update, KeyboardButton, ReplyKeyboardMarkup, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, ConversationHandler
from database.db_manager import db
from bot.data.answer_bank import ANSWER_BANK, TOPIC_TO_BANK, add_answer_to_bank
from bot.keyboards import (
    get_teacher_main_keyboard, get_back_keyboard,
    get_answer_bank_keyboard, get_save_options_keyboard,
    get_teacher_quiz_menu, get_teacher_quiz_submenu,
    get_sections_keyboard
)
from config.section_configs import get_section_config


# Состояния
(SELECT_SECTION, SELECT_TOPIC, INPUT_QUESTION, ADD_PHOTO, SELECT_ANSWER, INPUT_CUSTOM_ANSWER, CONFIRM) = range(7)


async def quiz_create_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Начать создание квиза"""
    user_id = update.effective_user.id
    
    # Инициализируем данные
    context.user_data["quiz_creator"] = {}
    
    # Показываем выбор раздела
    await update.message.reply_text(
        "📝 **Создание вопроса с базой ответов**\n\n"
        "Выберите раздел:",
        parse_mode="Markdown",
        reply_markup=get_sections_keyboard()
    )
    return SELECT_SECTION


async def select_section(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Выбор раздела для квиза"""
    text = update.message.text
    user_id = update.effective_user.id
    sections = db.get_sections()
    
    if text == "« Назад":
        await update.message.reply_text(
            "Панель учителя",
            reply_markup=get_teacher_main_keyboard()
        )
        context.user_data.pop("quiz_creator", None)
        return ConversationHandler.END
    
    for section in sections:
        if section['icon'] in text:
            context.user_data["quiz_creator"]["section_id"] = section["id"]
            context.user_data["quiz_creator"]["section_name"] = section["name"]
            
            # Показываем меню карточек для этого раздела
            await update.message.reply_text(
                f"📝 **Создание вопроса**\n"
                f"Раздел: {section['name']}\n\n"
                f"Выберите тему:",
                parse_mode="Markdown",
                reply_markup=get_teacher_quiz_menu(section["id"])
            )
            return SELECT_TOPIC
    
    await update.message.reply_text("Пожалуйста, выберите раздел из меню")
    return SELECT_SECTION


async def select_topic(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Выбор темы квиза"""
    text = update.message.text
    user_id = update.effective_user.id
    section_id = context.user_data["quiz_creator"]["section_id"]
    
    if text == "« Назад":
        # Возвращаемся к выбору раздела
        await update.message.reply_text(
            "Выберите раздел:",
            reply_markup=get_sections_keyboard()
        )
        return SELECT_SECTION
    
    # === ЕГЭ ПРОФИЛЬ ===
    if section_id == "ege_profile":
        # Обработка выбора "Первая часть"
        if text == "1️⃣ Первая часть (задания 1-12)":
            context.user_data["quiz_creator"]["quiz_category"] = "first_part"
            
            # Получаем список заданий из конфига
            config = get_section_config(section_id)
            quiz_config = config.get("quiz_config", {})
            topics = quiz_config.get("first_part_topics", [])
            
            # Создаем клавиатуру с заданиями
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
                "1️⃣ **Первая часть**\n\nВыберите задание:",
                parse_mode="Markdown",
                reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
            )
            return SELECT_TOPIC
        
        # Обработка выбора отдельных тем
        elif text in ["📈 Графики функций", "📐 Тригонометрия", "📏 Планиметрия", "🧊 Стереометрия"]:
            topic_map = {
                "📈 Графики функций": "quiz_graphs",
                "📐 Тригонометрия": "quiz_trigonometry",
                "📏 Планиметрия": "quiz_planimetry",
                "🧊 Стереометрия": "quiz_stereometry",
            }
            context.user_data["quiz_creator"]["topic_id"] = topic_map[text]
            await ask_question_text(update, context, user_id)
            return INPUT_QUESTION
        
        # Обработка выбора конкретного задания из первой части
        elif context.user_data["quiz_creator"].get("quiz_category") == "first_part":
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
            
            if text in first_part_map:
                context.user_data["quiz_creator"]["topic_id"] = first_part_map[text]
                await ask_question_text(update, context, user_id)
                return INPUT_QUESTION
    
    # === ЕГЭ БАЗА ===
    elif section_id == "ege_base":
        if text in ["🔢 Алгебра", "📐 Геометрия"]:
            # Сохраняем категорию
            category_name = text[2:]  # убираем иконку
            context.user_data["quiz_creator"]["quiz_category"] = category_name
            
            # Получаем темы для этой категории
            config = get_section_config(section_id)
            quiz_config = config.get("quiz_config", {})
            categories = quiz_config.get("categories", [])
            
            for cat in categories:
                if cat["name"] == category_name:
                    topics = cat.get("topics", [])
                    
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
                    keyboard.append([KeyboardButton("« Назад")])
                    
                    await update.message.reply_text(
                        f"{text}\n\nВыберите тему:",
                        parse_mode="Markdown",
                        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
                    )
                    return SELECT_TOPIC
        
        # Обработка выбора конкретной темы из категории
        elif "quiz_category" in context.user_data["quiz_creator"]:
            config = get_section_config(section_id)
            quiz_config = config.get("quiz_config", {})
            categories = quiz_config.get("categories", [])
            category_name = context.user_data["quiz_creator"]["quiz_category"]
            
            for cat in categories:
                if cat["name"] == category_name:
                    for topic in cat.get("topics", []):
                        if topic["name"] in text or topic['name'].split()[1] in text:
                            context.user_data["quiz_creator"]["topic_id"] = topic["id"]
                            await ask_question_text(update, context, user_id)
                            return INPUT_QUESTION
    
    # === ШКОЛЬНАЯ ПРОГРАММА ===
    elif section_id == "school":
        if text in ["5️⃣6️⃣ 5-6 классы", "7️⃣8️⃣ 7-8 классы", "9️⃣ 9 класс", "🔟1️⃣1️⃣ 10-11 классы"]:
            # Сохраняем класс
            class_map = {
                "5️⃣6️⃣ 5-6 классы": "5-6 классы",
                "7️⃣8️⃣ 7-8 классы": "7-8 классы",
                "9️⃣ 9 класс": "9 класс",
                "🔟1️⃣1️⃣ 10-11 классы": "10-11 классы"
            }
            context.user_data["quiz_creator"]["quiz_class"] = class_map[text]
            
            # Получаем категории для этого класса
            config = get_section_config(section_id)
            quiz_config = config.get("quiz_config", {})
            classes = quiz_config.get("classes", [])
            
            for cls in classes:
                if cls["name"] == class_map[text]:
                    categories = cls.get("categories", [])
                    
                    # Создаем клавиатуру с категориями
                    keyboard = []
                    for cat in categories:
                        btn_text = f"{cat['icon']} {cat['name']}"
                        keyboard.append([KeyboardButton(btn_text)])
                    keyboard.append([KeyboardButton("« Назад")])
                    
                    await update.message.reply_text(
                        f"{text}\n\nВыберите категорию:",
                        parse_mode="Markdown",
                        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
                    )
                    return SELECT_TOPIC
        
        # Выбор категории (Алгебра/Геометрия)
        elif "quiz_class" in context.user_data["quiz_creator"] and "quiz_category" not in context.user_data["quiz_creator"]:
            if text in ["🔢 Алгебра", "📐 Геометрия"]:
                context.user_data["quiz_creator"]["quiz_category"] = text[2:]
                
                # Получаем темы для этой категории
                config = get_section_config(section_id)
                quiz_config = config.get("quiz_config", {})
                classes = quiz_config.get("classes", [])
                class_name = context.user_data["quiz_creator"]["quiz_class"]
                category_name = text[2:]
                
                for cls in classes:
                    if cls["name"] == class_name:
                        for cat in cls.get("categories", []):
                            if cat["name"] == category_name:
                                topics = cat.get("topics", [])
                                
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
                                keyboard.append([KeyboardButton("« Назад")])
                                
                                await update.message.reply_text(
                                    f"{text}\n\nВыберите тему:",
                                    parse_mode="Markdown",
                                    reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
                                )
                                return SELECT_TOPIC
        
        # Выбор конкретной темы
        elif "quiz_class" in context.user_data["quiz_creator"] and "quiz_category" in context.user_data["quiz_creator"]:
            config = get_section_config(section_id)
            quiz_config = config.get("quiz_config", {})
            classes = quiz_config.get("classes", [])
            class_name = context.user_data["quiz_creator"]["quiz_class"]
            category_name = context.user_data["quiz_creator"]["quiz_category"]
            
            for cls in classes:
                if cls["name"] == class_name:
                    for cat in cls.get("categories", []):
                        if cat["name"] == category_name:
                            for topic in cat.get("topics", []):
                                if topic["name"] in text:
                                    context.user_data["quiz_creator"]["topic_id"] = topic["id"]
                                    await ask_question_text(update, context, user_id)
                                    return INPUT_QUESTION
    
    # === ОГЭ ===
    elif section_id == "oge":
        topic_map = {
            "🔢 Числа и вычисления": "oge_1",
            "🔣 Алгебраические выражения": "oge_2",
            "⚖️ Уравнения и неравенства": "oge_3",
            "📈 Функции и графики": "oge_4",
            "📐 Геометрия": "oge_7",
        }
        if text in topic_map:
            context.user_data["quiz_creator"]["topic_id"] = topic_map[text]
            await ask_question_text(update, context, user_id)
            return INPUT_QUESTION
    
    # Если ничего не подошло
    await update.message.reply_text("Пожалуйста, выберите тему из меню")
    return SELECT_TOPIC


async def ask_question_text(update: Update, context: ContextTypes.DEFAULT_TYPE, user_id):
    """Запросить текст вопроса"""
    await update.message.reply_text(
        "Введите текст задачи:",
        reply_markup=ReplyKeyboardMarkup([[KeyboardButton("« Назад")]], resize_keyboard=True)
    )


async def input_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ввод текста вопроса"""
    text = update.message.text
    user_id = update.effective_user.id
    
    if text == "« Назад":
        # Возвращаемся к выбору темы
        section_id = context.user_data["quiz_creator"]["section_id"]
        await update.message.reply_text(
            "Выберите тему:",
            reply_markup=get_teacher_quiz_menu(section_id)
        )
        return SELECT_TOPIC
    
    context.user_data["quiz_creator"]["question_text"] = text
    
    # Спрашиваем про фото
    keyboard = [
        [KeyboardButton("✅ Добавить фото")],
        [KeyboardButton("⏭ Пропустить")],
        [KeyboardButton("« Назад")]
    ]
    await update.message.reply_text(
        "Хотите добавить фото?",
        reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    )
    return ADD_PHOTO


async def add_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка фото"""
    text = update.message.text if update.message.text else ""
    user_id = update.effective_user.id
    
    if update.message.photo:
        photo = update.message.photo[-1]
        context.user_data["quiz_creator"]["photo"] = photo.file_id
        await show_answer_selection(update, context, user_id)
        return SELECT_ANSWER
    
    if text == "« Назад":
        await update.message.reply_text(
            "Введите текст задачи:",
            reply_markup=ReplyKeyboardMarkup([[KeyboardButton("« Назад")]], resize_keyboard=True)
        )
        return INPUT_QUESTION
    
    if text == "✅ Добавить фото":
        context.user_data["awaiting_quiz_photo"] = True
        await update.message.reply_text(
            "Отправьте фото:",
            reply_markup=ReplyKeyboardMarkup([[KeyboardButton("« Назад")]], resize_keyboard=True)
        )
        return ADD_PHOTO
    
    elif text == "⏭ Пропустить":
        context.user_data["quiz_creator"]["photo"] = None
        await show_answer_selection(update, context, user_id)
        return SELECT_ANSWER
    
    else:
        keyboard = [
            [KeyboardButton("✅ Добавить фото")], 
            [KeyboardButton("⏭ Пропустить")],
            [KeyboardButton("« Назад")]
        ]
        await update.message.reply_text(
            "Выберите действие:",
            reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        )
        return ADD_PHOTO


async def show_answer_selection(update: Update, context: ContextTypes.DEFAULT_TYPE, user_id):
    """Показать выбор ответа из базы"""
    topic_id = context.user_data["quiz_creator"]["topic_id"]
    bank_key = TOPIC_TO_BANK.get(topic_id, "calculations")
    bank = ANSWER_BANK[bank_key]
    
    context.user_data["quiz_creator"]["bank_key"] = bank_key
    context.user_data["quiz_creator"]["bank_name"] = bank["name"]
    context.user_data["quiz_creator"]["bank_answers"] = bank["answers"].copy()
    
    # Сохраняем текущую страницу
    context.user_data["bank_page"] = 0
    
    text = (
        f"📚 **База ответов: {bank['name']}**\n\n"
        f"Выберите **правильный ответ** из базы\n"
        f"или нажмите '✏️ Ввести свой ответ'"
    )
    
    # Если это callback (пришли из добавления фото), используем edit
    if update.callback_query:
        await update.callback_query.message.edit_text(
            text,
            parse_mode="Markdown",
            reply_markup=get_answer_bank_keyboard(bank["answers"], page=0)
        )
    else:
        await update.message.reply_text(
            text,
            parse_mode="Markdown",
            reply_markup=get_answer_bank_keyboard(bank["answers"], page=0)
        )


async def handle_bank_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка выбора из базы"""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    user_id = query.from_user.id
    
    if "quiz_creator" not in context.user_data:
        await query.message.reply_text("❌ Сессия потеряна")
        return ConversationHandler.END
    
    if data == "bank_cancel":
        await query.message.delete()
        await query.message.reply_text(
            "❌ Создание отменено",
            reply_markup=get_teacher_main_keyboard()
        )
        context.user_data.pop("quiz_creator", None)
        return ConversationHandler.END
    
    if data == "bank_custom":
        await query.message.delete()
        await query.message.reply_text(
            "✏️ Введите свой вариант правильного ответа:",
            reply_markup=ReplyKeyboardMarkup([[KeyboardButton("« Назад")]], resize_keyboard=True)
        )
        return INPUT_CUSTOM_ANSWER
    
    if data.startswith("bank_page_"):
        page = int(data.split("_")[2])
        context.user_data["bank_page"] = page
        bank_answers = context.user_data["quiz_creator"]["bank_answers"]
        
        await query.message.edit_text(
            f"📚 **База ответов: {context.user_data['quiz_creator']['bank_name']}**\n\n"
            f"Выберите **правильный ответ** из базы\n"
            f"или нажмите '✏️ Ввести свой ответ'",
            parse_mode="Markdown",
            reply_markup=get_answer_bank_keyboard(bank_answers, page)
        )
        return SELECT_ANSWER
    
    if data.startswith("bank_"):
        idx = int(data.split("_")[1])
        bank_answers = context.user_data["quiz_creator"]["bank_answers"]
        correct_answer = bank_answers[idx]
        
        context.user_data["quiz_creator"]["correct_answer"] = correct_answer
        context.user_data["quiz_creator"]["is_custom"] = False
        
        await show_preview(query, context, user_id)
        return CONFIRM


async def input_custom_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Ввод своего ответа"""
    text = update.message.text
    user_id = update.effective_user.id
    
    if text == "« Назад":
        await show_answer_selection(update, context, user_id)
        return SELECT_ANSWER
    
    context.user_data["quiz_creator"]["correct_answer"] = text
    context.user_data["quiz_creator"]["is_custom"] = True
    
    # Добавляем новый ответ в базу данных
    bank_key = context.user_data["quiz_creator"]["bank_key"]
    add_answer_to_bank(bank_key, text)
    
    # Обновляем список ответов в сессии
    context.user_data["quiz_creator"]["bank_answers"] = ANSWER_BANK[bank_key]["answers"].copy()
    
    await show_preview_from_message(update.message, context, user_id)
    return CONFIRM


async def show_preview(query, context, user_id):
    """Показать предпросмотр вопроса из callback"""
    data = context.user_data["quiz_creator"]
    bank_answers = data.get("bank_answers", [])
    correct_answer = data["correct_answer"]
    
    # Выбираем 3 случайных неправильных ответа из базы
    wrong_answers = [a for a in bank_answers if a != correct_answer]
    
    # Если недостаточно неправильных ответов, добавляем похожие числа
    while len(wrong_answers) < 3:
        try:
            if correct_answer.replace('.', '').replace('-', '').isdigit():
                num = float(correct_answer)
                new_wrong = str(num + len(wrong_answers) + 1)
                if new_wrong not in wrong_answers and new_wrong != correct_answer:
                    wrong_answers.append(new_wrong)
            else:
                wrong_answers.append(f"[вариант {len(wrong_answers)+1}]")
        except:
            wrong_answers.append(f"[вариант {len(wrong_answers)+1}]")
    
    # Берем только первые 3
    selected_wrong = random.sample(wrong_answers, 3) if len(wrong_answers) >= 3 else wrong_answers
    
    # Формируем все варианты
    all_options = selected_wrong + [correct_answer]
    random.shuffle(all_options)
    
    # Сохраняем для финального сохранения
    context.user_data["quiz_creator"]["final_options"] = all_options
    
    preview = f"📝 **Предпросмотр вопроса**\n\n"
    preview += f"**Вопрос:** {data['question_text']}\n\n"
    preview += f"**Варианты ответов:**\n"
    
    for i, opt in enumerate(all_options, 1):
        if opt == correct_answer:
            preview += f"{i}. ✅ {opt} (правильный)\n"
        else:
            preview += f"{i}. {opt}\n"
    
    if data.get("is_custom"):
        preview += f"\n*Новый ответ добавлен в базу*"
    
    await query.message.edit_text(
        preview,
        parse_mode="Markdown",
        reply_markup=get_save_options_keyboard()
    )


async def show_preview_from_message(message, context, user_id):
    """Показать предпросмотр вопроса из обычного сообщения"""
    data = context.user_data["quiz_creator"]
    bank_answers = data.get("bank_answers", [])
    correct_answer = data["correct_answer"]
    
    # Выбираем 3 случайных неправильных ответа из базы
    wrong_answers = [a for a in bank_answers if a != correct_answer]
    
    # Если недостаточно неправильных ответов, добавляем похожие числа
    while len(wrong_answers) < 3:
        try:
            if correct_answer.replace('.', '').replace('-', '').isdigit():
                num = float(correct_answer)
                new_wrong = str(num + len(wrong_answers) + 1)
                if new_wrong not in wrong_answers and new_wrong != correct_answer:
                    wrong_answers.append(new_wrong)
            else:
                wrong_answers.append(f"[вариант {len(wrong_answers)+1}]")
        except:
            wrong_answers.append(f"[вариант {len(wrong_answers)+1}]")
    
    # Берем только первые 3
    selected_wrong = random.sample(wrong_answers, 3) if len(wrong_answers) >= 3 else wrong_answers
    
    # Формируем все варианты
    all_options = selected_wrong + [correct_answer]
    random.shuffle(all_options)
    
    # Сохраняем для финального сохранения
    context.user_data["quiz_creator"]["final_options"] = all_options
    
    preview = f"📝 **Предпросмотр вопроса**\n\n"
    preview += f"**Вопрос:** {data['question_text']}\n\n"
    preview += f"**Варианты ответов:**\n"
    
    for i, opt in enumerate(all_options, 1):
        if opt == correct_answer:
            preview += f"{i}. ✅ {opt} (правильный)\n"
        else:
            preview += f"{i}. {opt}\n"
    
    if data.get("is_custom"):
        preview += f"\n*Новый ответ добавлен в базу*"
    
    await message.reply_text(
        preview,
        parse_mode="Markdown",
        reply_markup=get_save_options_keyboard()
    )


async def handle_save_callback(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка сохранения"""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    user_id = query.from_user.id
    
    if data == "save_no":
        await query.message.delete()
        await query.message.reply_text(
            "❌ Создание отменено",
            reply_markup=get_teacher_main_keyboard()
        )
        context.user_data.pop("quiz_creator", None)
        return ConversationHandler.END
    
    if data == "save_shuffle":
        await show_preview(query, context, user_id)
        return CONFIRM
    
    if data == "save_yes":
        q_data = context.user_data["quiz_creator"]
        
        options = q_data["final_options"]
        correct_answer = q_data["correct_answer"]
        correct_index = options.index(correct_answer)
        
        question_data = {
            "question_text": q_data["question_text"],
            "question_image": q_data.get("photo"),
            "options": options,
            "correct_option": correct_index,
            "explanation": f"Из базы {q_data.get('bank_name', 'ответов')}",
            "created_by": user_id
        }
        
        # Сохраняем в БД
        section_id = q_data["section_id"]
        topic_id = q_data["topic_id"]
        
        db.add_quiz_question(section_id, topic_id, question_data)
        
        await query.message.edit_text(
            "✅ Вопрос успешно сохранен!"
        )
        
        await query.message.reply_text(
            "Хотите создать еще один вопрос?",
            reply_markup=ReplyKeyboardMarkup([
                [KeyboardButton("✅ Да")],
                [KeyboardButton("🏠 В главное меню")]
            ], resize_keyboard=True)
        )
        
        # Очищаем данные
        context.user_data.pop("quiz_creator", None)
        if "awaiting_quiz_photo" in context.user_data:
            del context.user_data["awaiting_quiz_photo"]
        
        return ConversationHandler.END


async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Отмена"""
    user_id = update.effective_user.id
    context.user_data.pop("quiz_creator", None)
    if "awaiting_quiz_photo" in context.user_data:
        del context.user_data["awaiting_quiz_photo"]
    
    await update.message.reply_text(
        "❌ Создание отменено",
        reply_markup=get_teacher_main_keyboard()
    )
    return ConversationHandler.END