"""
Модуль со всеми клавиатурами для бота
"""

from telegram import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardButton, InlineKeyboardMarkup
from database.db_manager import db
from config.section_configs import SECTION_CONFIGS, get_section_config


# ========== ОСНОВНЫЕ КЛАВИАТУРЫ ==========

def get_main_keyboard(is_teacher=False):
    """
    Главное меню бота
    
    Args:
        is_teacher (bool): Является ли пользователь учителем
        
    Returns:
        ReplyKeyboardMarkup: Клавиатура главного меню
    """
    keyboard = [
        [KeyboardButton("📚 Разделы математики")],
        [KeyboardButton("📋 Мои ДЗ"), KeyboardButton("📊 Мой прогресс")],
        [KeyboardButton("📅 Записаться на занятие")],
    ]
    
    if is_teacher:
        keyboard.append([KeyboardButton("👨‍🏫 Режим учителя (вкл/выкл)")])
    
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def get_back_keyboard():
    """Простая клавиатура с кнопкой 'Назад'"""
    return ReplyKeyboardMarkup([[KeyboardButton("« Назад")]], resize_keyboard=True)


def get_cancel_keyboard():
    """Клавиатура с кнопкой 'Отмена'"""
    return ReplyKeyboardMarkup([[KeyboardButton("« Отмена")]], resize_keyboard=True)


# ========== КАТЕГОРИИ МАТЕРИАЛОВ ==========

def get_material_categories():
    """
    Единый список категорий материалов для учеников и учителей
    
    Returns:
        list: Список словарей с информацией о категориях
    """
    return [
        {
            "id": "theory", 
            "name": "Теория по темам", 
            "icon": "📖", 
            "student_btn": "📖 Теория по темам", 
            "teacher_btn": "Теория по темам"
        },
        {
            "id": "tasks", 
            "name": "Сборники задач", 
            "icon": "📚", 
            "student_btn": "📚 Сборники задач", 
            "teacher_btn": "Сборники задач"
        },
        {
            "id": "quiz_cards", 
            "name": "Карточки с задачами", 
            "icon": "📝", 
            "student_btn": "📝 Карточки с задачами", 
            "teacher_btn": "Карточки с задачами"
        },
        {
            "id": "useful_files", 
            "name": "Полезные файлы", 
            "icon": "📂", 
            "student_btn": "📂 Полезные файлы", 
            "teacher_btn": "Полезные файлы"
        }
    ]

# ========== КЛАВИАТУРЫ ДЛЯ УЧЕНИКОВ ==========

def get_sections_keyboard():
    """
    Клавиатура с разделами математики для учеников
    
    Returns:
        ReplyKeyboardMarkup: Клавиатура с разделами
    """
    sections = db.get_sections()
    keyboard = []
    row = []
    
    for section in sections:
        row.append(KeyboardButton(f"{section['icon']} {section['name']}"))
        if len(row) == 2:
            keyboard.append(row)
            row = []
    
    if row:
        keyboard.append(row)
    
    keyboard.append([KeyboardButton("« Назад")])
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def get_student_categories_keyboard():
    """
    Клавиатура с категориями материалов для ученика
    
    Returns:
        ReplyKeyboardMarkup: Клавиатура с категориями
    """
    keyboard = [
        [KeyboardButton("📖 Теория по темам")],
        [KeyboardButton("📚 Сборники задач")],
        [KeyboardButton("📝 Карточки с задачами")],
        [KeyboardButton("📂 Полезные файлы")],
        [KeyboardButton("« Назад")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def get_topics_keyboard(section_id):
    """
    Клавиатура с темами для выбранного раздела
    
    Args:
        section_id (str): ID раздела
        
    Returns:
        ReplyKeyboardMarkup: Клавиатура с темами
    """
    topics = db.get_topics_by_section(section_id)
    
    keyboard = []
    row = []
    
    for topic in topics:
        # Используем название темы прямо из базы данных
        btn_text = topic['name']  # Берем то, что лежит в БД
        row.append(KeyboardButton(btn_text))
        if len(row) == 2:
            keyboard.append(row)
            row = []
    
    if row:
        keyboard.append(row)
    
    keyboard.append([KeyboardButton("« Назад")])
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


# ========== КЛАВИАТУРЫ ДЛЯ КАРТОЧЕК С ЗАДАЧАМИ ==========

def get_quiz_section_menu(section_id):
    """
    Получить меню карточек для конкретного раздела
    
    Args:
        section_id (str): ID раздела
        
    Returns:
        ReplyKeyboardMarkup: Клавиатура для выбора карточек
    """
    config = get_section_config(section_id)
    quiz_config = config.get("quiz_config", {})
    quiz_type = quiz_config.get("type", "simple")
    
    if quiz_type == "complex" and section_id == "ege_profile":
        # Для ЕГЭ Профиль - специальное меню
        keyboard = [
            [KeyboardButton("1️⃣ Первая часть (задания 1-12)")],
            [KeyboardButton("📈 Графики функций")],
            [KeyboardButton("📐 Тригонометрия")],
            [KeyboardButton("📏 Планиметрия")],
            [KeyboardButton("🧊 Стереометрия")],
            [KeyboardButton("« Назад")]
        ]
        return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    elif quiz_type == "by_category" and section_id == "ege_base":
        # Для ЕГЭ База - категории Алгебра/Геометрия
        keyboard = [
            [KeyboardButton("🔢 Алгебра")],
            [KeyboardButton("📐 Геометрия")],
            [KeyboardButton("« Назад")]
        ]
        return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    elif quiz_type == "by_class_with_categories" and section_id == "school":
        # Для школы - классы
        keyboard = [
            [KeyboardButton("5️⃣6️⃣ 5-6 классы")],
            [KeyboardButton("7️⃣8️⃣ 7-8 классы")],
            [KeyboardButton("9️⃣ 9 класс")],
            [KeyboardButton("🔟1️⃣1️⃣ 10-11 классы")],
            [KeyboardButton("« Назад")]
        ]
        return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    else:
        # Для ОГЭ и других - простой список тем
        topics = quiz_config.get("topics", [])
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
        return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def get_quiz_category_topics_keyboard(section_id, category_name):
    """
    Получить клавиатуру с темами для категории
    """
    config = get_section_config(section_id)
    quiz_config = config.get("quiz_config", {})
    
    # Для ЕГЭ Профиль - первая часть
    if section_id == "ege_profile" and category_name == "first_part":
        topics = quiz_config.get("first_part_topics", [])
        keyboard = []
        row = []
        
        for topic in topics:
            btn_text = f"{topic['name']}"  # Уже с эмодзи в названии
            row.append(KeyboardButton(btn_text))
            if len(row) == 2:
                keyboard.append(row)
                row = []
        
        if row:
            keyboard.append(row)
        
        keyboard.append([KeyboardButton("« Назад")])
        return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    # Для ЕГЭ База
    elif section_id == "ege_base":
        categories = quiz_config.get("categories", [])
        for cat in categories:
            if cat["name"] == category_name:
                topics = cat.get("topics", [])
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
                return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    # Для школы
    elif section_id == "school":
        classes = quiz_config.get("classes", [])
        for cls in classes:
            if cls["name"] == category_name:
                categories = cls.get("categories", [])
                keyboard = []
                
                for cat in categories:
                    btn_text = f"{cat['icon']} {cat['name']}"
                    keyboard.append([KeyboardButton(btn_text)])
                
                keyboard.append([KeyboardButton("« Назад")])
                return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    return get_back_keyboard()


def get_school_topic_keyboard(section_id, class_name, category_name):
    """
    Получить клавиатуру с темами для школы (после выбора категории)
    
    Args:
        section_id (str): ID раздела
        class_name (str): Название класса
        category_name (str): Название категории
        
    Returns:
        ReplyKeyboardMarkup: Клавиатура с темами
    """
    config = get_section_config(section_id)
    quiz_config = config.get("quiz_config", {})
    classes = quiz_config.get("classes", [])
    
    for cls in classes:
        if cls["name"] == class_name:
            categories = cls.get("categories", [])
            for cat in categories:
                if cat["name"] == category_name:
                    topics = cat.get("topics", [])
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
                    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    return get_back_keyboard()


# ========== INLINE КЛАВИАТУРЫ ДЛЯ КВИЗОВ ==========

def get_quiz_options_keyboard(options):
    """
    Инлайн клавиатура с вариантами ответов для квизов
    
    Args:
        options (list): Список вариантов ответов
        
    Returns:
        InlineKeyboardMarkup: Инлайн клавиатура с вариантами
    """
    keyboard = []
    for i, opt in enumerate(options):
        letter = chr(65 + i)
        display_text = opt if len(opt) <= 30 else opt[:27] + "..."
        btn_text = f"{letter}. {display_text}"
        keyboard.append([InlineKeyboardButton(btn_text, callback_data=f"qa_{i}")])
    
    keyboard.append([InlineKeyboardButton("🏁 Завершить", callback_data="qf")])
    return InlineKeyboardMarkup(keyboard)


def get_quiz_restart_keyboard():
    """
    Инлайн клавиатура для перезапуска квиза после завершения
    
    Returns:
        InlineKeyboardMarkup: Клавиатура с вариантами действий
    """
    keyboard = [
        [InlineKeyboardButton("🔄 Пройти заново", callback_data="qr")],
        [InlineKeyboardButton("📚 К выбору темы", callback_data="bqt")],
        [InlineKeyboardButton("🏠 Главное меню", callback_data="bm")]
    ]
    return InlineKeyboardMarkup(keyboard)


# ========== КЛАВИАТУРЫ ДЛЯ УЧИТЕЛЯ ==========

def get_teacher_main_keyboard():
    """
    Главное меню учителя
    """
    keyboard = [
        [KeyboardButton("📤 Загрузить материал")],
        [KeyboardButton("📝 Создать карточки")],
        [KeyboardButton("🗑 Управление файлами")],
        [KeyboardButton("📋 Создать ДЗ"), KeyboardButton("📝 Заполнить прогресс")],
        [KeyboardButton("👥 Мои ученики"), KeyboardButton("📊 Google Sheets")],
        [KeyboardButton("✅ Проверить ДЗ")],
        [KeyboardButton("👨‍🏫 Выйти из режима учителя")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def get_teacher_categories_keyboard():
    """
    Клавиатура с категориями материалов для учителя
    
    Returns:
        ReplyKeyboardMarkup: Клавиатура с категориями
    """
    categories = get_material_categories()
    keyboard = []
    
    for cat in categories:
        keyboard.append([KeyboardButton(cat["teacher_btn"])])
    
    keyboard.append([KeyboardButton("« Назад")])
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def get_teacher_quiz_menu(section_id):
    """
    Меню создания карточек для учителя (в зависимости от раздела)
    
    Args:
        section_id (str): ID раздела
        
    Returns:
        ReplyKeyboardMarkup: Клавиатура для создания карточек
    """
    if section_id == "ege_profile":
        keyboard = [
            [KeyboardButton("1️⃣ Первая часть (задания 1-12)")],
            [KeyboardButton("📈 Графики функций")],
            [KeyboardButton("📐 Тригонометрия")],
            [KeyboardButton("📏 Планиметрия")],
            [KeyboardButton("🧊 Стереометрия")],
            [KeyboardButton("« Назад")]
        ]
    elif section_id == "ege_base":
        keyboard = [
            [KeyboardButton("🔢 Алгебра")],
            [KeyboardButton("📐 Геометрия")],
            [KeyboardButton("« Назад")]
        ]
    elif section_id == "school":
        keyboard = [
            [KeyboardButton("5️⃣6️⃣ 5-6 классы")],
            [KeyboardButton("7️⃣8️⃣ 7-8 классы")],
            [KeyboardButton("9️⃣ 9 класс")],
            [KeyboardButton("🔟1️⃣1️⃣ 10-11 классы")],
            [KeyboardButton("« Назад")]
        ]
    else:  # ОГЭ
        keyboard = [
            [KeyboardButton("🔢 Числа и вычисления")],
            [KeyboardButton("🔣 Алгебраические выражения")],
            [KeyboardButton("⚖️ Уравнения и неравенства")],
            [KeyboardButton("📈 Функции и графики")],
            [KeyboardButton("📐 Геометрия")],
            [KeyboardButton("« Назад")]
        ]
    
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def get_teacher_quiz_submenu(section_id, category):
    """
    Подменю для выбора конкретной темы при создании карточек
    """
    config = get_section_config(section_id)
    quiz_config = config.get("quiz_config", {})
    
    if section_id == "ege_profile":
        if category == "first_part":
            topics = quiz_config.get("first_part_topics", [])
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
            return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
        else:
            # Для отдельных тем
            keyboard = [
                [KeyboardButton("📈 Графики функций")],
                [KeyboardButton("📐 Тригонометрия")],
                [KeyboardButton("📏 Планиметрия")],
                [KeyboardButton("🧊 Стереометрия")],
                [KeyboardButton("« Назад")]
            ]
            return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    elif section_id == "ege_base":
        categories = quiz_config.get("categories", [])
        for cat in categories:
            if cat["name"] == category:
                topics = cat.get("topics", [])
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
                return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    elif section_id == "school":
        classes = quiz_config.get("classes", [])
        for cls in classes:
            if cls["name"] == category:
                categories = cls.get("categories", [])
                keyboard = []
                
                for cat in categories:
                    btn_text = f"{cat['icon']} {cat['name']}"
                    keyboard.append([KeyboardButton(btn_text)])
                
                keyboard.append([KeyboardButton("« Назад")])
                return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    else:  # ОГЭ
        # Простой список всех тем
        keyboard = [
            [KeyboardButton("🔢 Числа и вычисления")],
            [KeyboardButton("🔣 Алгебраические выражения")],
            [KeyboardButton("⚖️ Уравнения и неравенства")],
            [KeyboardButton("📈 Функции и графики")],
            [KeyboardButton("📐 Геометрия")],
            [KeyboardButton("« Назад")]
        ]
        return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)
    
    # Если ничего не найдено
    return get_back_keyboard()


def get_teacher_students_management_keyboard(students):
    """
    Клавиатура для управления учениками (с кнопками удаления)
    
    Args:
        students (list): Список учеников
        
    Returns:
        ReplyKeyboardMarkup: Клавиатура с учениками
    """
    keyboard = []
    for student in students:
        name = student.get('note', student['first_name'])
        keyboard.append([KeyboardButton(f"❌ {name}")])
    
    keyboard.append([KeyboardButton("« Назад")])
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


# ========== INLINE КЛАВИАТУРЫ ДЛЯ ВЫБОРА ОТВЕТА (УЧИТЕЛЬ) ==========

def get_answer_bank_keyboard(answers, page=0, items_per_page=8):
    """
    Инлайн клавиатура для выбора ответа из базы
    
    Args:
        answers (list): Список ответов из базы
        page (int): Номер текущей страницы
        items_per_page (int): Количество элементов на странице
        
    Returns:
        InlineKeyboardMarkup: Инлайн клавиатура с ответами
    """
    start = page * items_per_page
    end = min(start + items_per_page, len(answers))
    page_answers = answers[start:end]
    
    keyboard = []
    for i, answer in enumerate(page_answers):
        display_answer = answer if len(answer) <= 25 else answer[:22] + "..."
        btn_text = f"{start + i + 1}. {display_answer}"
        keyboard.append([InlineKeyboardButton(btn_text, callback_data=f"bank_{start + i}")])
    
    nav_row = []
    if page > 0:
        nav_row.append(InlineKeyboardButton("◀️ Назад", callback_data=f"bank_page_{page-1}"))
    if end < len(answers):
        nav_row.append(InlineKeyboardButton("Вперед ▶️", callback_data=f"bank_page_{page+1}"))
    if nav_row:
        keyboard.append(nav_row)
    
    keyboard.append([InlineKeyboardButton("✏️ Ввести свой ответ", callback_data="bank_custom")])
    keyboard.append([InlineKeyboardButton("❌ Отмена", callback_data="bank_cancel")])
    
    return InlineKeyboardMarkup(keyboard)


def get_save_options_keyboard():
    """
    Инлайн клавиатура с опциями сохранения вопроса
    
    Returns:
        InlineKeyboardMarkup: Клавиатура с опциями
    """
    keyboard = [
        [InlineKeyboardButton("✅ Сохранить", callback_data="save_yes")],
        [InlineKeyboardButton("🔄 Перемешать варианты", callback_data="save_shuffle")],
        [InlineKeyboardButton("❌ Отмена", callback_data="save_no")]
    ]
    return InlineKeyboardMarkup(keyboard)


# ========== INLINE КЛАВИАТУРЫ ДЛЯ ФАЙЛОВ ==========

def get_files_inline_keyboard(files, back_data, page=0, items_per_page=5):
    """
    Инлайн клавиатура для списка файлов с пагинацией
    """
    print(f"🔍 get_files_inline_keyboard START")
    print(f"  files type: {type(files)}, length: {len(files)}")
    print(f"  back_data: {back_data} (type: {type(back_data)})")
    print(f"  page: {page} (type: {type(page)})")
    print(f"  items_per_page: {items_per_page} (type: {type(items_per_page)})")
    
    try:
        start = page * items_per_page
        print(f"  start: {start}")
        
        end = min(start + items_per_page, len(files))
        print(f"  end: {end}")
        
        page_files = files[start:end]
        print(f"  page_files length: {len(page_files)}")
        
        keyboard = []
        
        for i, file in enumerate(page_files):
            print(f"  Processing file {i}: {file.get('id', 'no-id')}")
            
            # Получаем title
            title = file.get('title', 'Файл')
            print(f"    title: {title} (type: {type(title)})")
            
            btn_text = f"📄 {title[:30]}"
            print(f"    btn_text after slice: {btn_text}")
            
            if len(title) > 30:
                btn_text += "..."
                print(f"    btn_text after ellipsis: {btn_text}")
            
            # Получаем id
            file_id = file.get('id')
            print(f"    file_id: {file_id} (type: {type(file_id)})")
            
            callback_data = f"download_{file_id}"
            print(f"    callback_data: {callback_data}")
            
            keyboard.append([InlineKeyboardButton(btn_text, callback_data=callback_data)])
        
        # Навигация
        nav_row = []
        total_pages = (len(files) + items_per_page - 1) // items_per_page
        print(f"  total_pages: {total_pages}")
        
        if total_pages > 1:
            nav_text = f"📄 {page + 1}/{total_pages}"
            print(f"  nav_text: {nav_text}")
            nav_row.append(InlineKeyboardButton(nav_text, callback_data="noop"))
        
        if page > 0:
            prev_callback = f"file_page_{page-1}_{back_data}"
            print(f"  prev_callback: {prev_callback}")
            nav_row.append(InlineKeyboardButton("◀️", callback_data=prev_callback))
        
        if end < len(files):
            next_callback = f"file_page_{page+1}_{back_data}"
            print(f"  next_callback: {next_callback}")
            nav_row.append(InlineKeyboardButton("▶️", callback_data=next_callback))
        
        if nav_row:
            keyboard.append(nav_row)
            print(f"  nav_row added, length: {len(nav_row)}")
        
        # Кнопка назад
        back_callback = f"back_{back_data}"
        print(f"  back_callback: {back_callback}")
        keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data=back_callback)])
        
        print(f"  keyboard ready, rows: {len(keyboard)}")
        return InlineKeyboardMarkup(keyboard)
        
    except Exception as e:
        print(f"❌ ОШИБКА В get_files_inline_keyboard: {e}")
        print(f"  Exception type: {type(e)}")
        import traceback
        traceback.print_exc()
        
        # Возвращаем простую клавиатуру в случае ошибки
        fallback_keyboard = [[InlineKeyboardButton("🔙 Назад", callback_data=f"back_{back_data}")]]
        return InlineKeyboardMarkup(fallback_keyboard)

# ========== КЛАВИАТУРЫ ДЛЯ ДОМАШНИХ ЗАДАНИЙ ==========

def get_homework_menu_keyboard(active_count=0, graded_count=0):
    """
    Клавиатура для меню домашних заданий ученика
    
    Args:
        active_count (int): Количество активных ДЗ
        graded_count (int): Количество проверенных ДЗ
        
    Returns:
        ReplyKeyboardMarkup: Клавиатура меню ДЗ
    """
    keyboard = []
    
    if active_count > 0:
        keyboard.append([KeyboardButton(f"📌 Активные ДЗ ({active_count})")])
    
    if graded_count > 0:
        keyboard.append([KeyboardButton(f"✅ Проверенные ДЗ ({graded_count})")])
    
    keyboard.append([KeyboardButton("« Назад")])
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def get_homework_answer_keyboard():
    """
    Клавиатура для отправки ответа на ДЗ
    
    Returns:
        ReplyKeyboardMarkup: Клавиатура с опциями ответа
    """
    keyboard = [
        [KeyboardButton("✅ Отправить")],
        [KeyboardButton("« Отмена")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


# ========== КЛАВИАТУРЫ ДЛЯ ПРОВЕРКИ ДЗ ==========

def get_check_menu_keyboard():
    """
    Клавиатура для меню проверки ДЗ
    
    Returns:
        ReplyKeyboardMarkup: Клавиатура с опциями проверки
    """
    keyboard = [
        [KeyboardButton("🆕 Новые ответы")],
        [KeyboardButton("📚 Архив проверенных")],
        [KeyboardButton("« Назад")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def get_grade_keyboard():
    """
    Клавиатура для выставления оценки
    
    Returns:
        ReplyKeyboardMarkup: Клавиатура с оценками
    """
    keyboard = [
        [KeyboardButton("5"), KeyboardButton("4")],
        [KeyboardButton("3"), KeyboardButton("2")],
        [KeyboardButton("✅ Поставить оценку")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


# ========== ВСПОМОГАТЕЛЬНЫЕ ФУНКЦИИ ==========

def get_yes_no_keyboard():
    """
    Клавиатура с вариантами Да/Нет
    
    Returns:
        ReplyKeyboardMarkup: Клавиатура с кнопками Да/Нет
    """
    keyboard = [
        [KeyboardButton("✅ Да")],
        [KeyboardButton("❌ Нет")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


def get_continue_keyboard():
    """
    Клавиатура для продолжения действий
    
    Returns:
        ReplyKeyboardMarkup: Клавиатура с опциями продолжения
    """
    keyboard = [
        [KeyboardButton("✅ Да, еще один")],
        [KeyboardButton("📚 В другие темы")],
        [KeyboardButton("🏠 В главное меню")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)


# ========== ЭКСПОРТ ==========

__all__ = [
    # Основные
    'get_main_keyboard',
    'get_back_keyboard',
    'get_cancel_keyboard',
    'get_material_categories',
    
    # Ученик - общее
    'get_sections_keyboard',
    'get_student_categories_keyboard',
    'get_topics_keyboard',
    
    # Ученик - карточки
    'get_quiz_section_menu',
    'get_quiz_category_topics_keyboard',
    'get_school_topic_keyboard',
    'get_quiz_options_keyboard',
    'get_quiz_restart_keyboard',
    
    # Учитель - общее
    'get_teacher_main_keyboard',
    'get_teacher_categories_keyboard',
    'get_teacher_quiz_menu',
    'get_teacher_quiz_submenu',
    'get_teacher_students_management_keyboard',
    
    # Учитель - создание карточек
    'get_answer_bank_keyboard',
    'get_save_options_keyboard',
    
    # Inline клавиатуры для файлов
    'get_files_inline_keyboard',
    
    # Домашние задания
    'get_homework_menu_keyboard',
    'get_homework_answer_keyboard',
    'get_check_menu_keyboard',
    'get_grade_keyboard',
    
    # Вспомогательные
    'get_yes_no_keyboard',
    'get_continue_keyboard',
]