from telegram import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardButton, InlineKeyboardMarkup
from database.db_manager import db

# ========== ОСНОВНЫЕ КЛАВИАТУРЫ ==========

def get_main_keyboard(is_teacher=False):
    """Главное меню"""
    keyboard = [
        [KeyboardButton("📚 Разделы математики")],
        [KeyboardButton("📋 Мои ДЗ"), KeyboardButton("📊 Мой прогресс")],
    ]
    
    if is_teacher:
        keyboard.append([KeyboardButton("👨‍🏫 Режим учителя (вкл/выкл)")])
    
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def get_back_keyboard():
    """Кнопка назад"""
    return ReplyKeyboardMarkup([[KeyboardButton("« Назад")]], resize_keyboard=True)

def get_material_categories():
    """Единый список категорий материалов"""
    return [
        {"id": "theory", "name": "Теория по темам", "icon": "📖", "student_btn": "📖 Теория по темам", "teacher_btn": "Теория по темам"},
        {"id": "tasks", "name": "Сборники задач", "icon": "📚", "student_btn": "📚 Сборники задач", "teacher_btn": "Сборники задач"},
        {"id": "quizzes", "name": "Квизы по формулам", "icon": "📊", "student_btn": "📊 Квизы по формулам", "teacher_btn": "Квизы"},
        {"id": "videos", "name": "Видео-разборы", "icon": "📹", "student_btn": "📹 Видео-разборы", "teacher_btn": "Видео-разборы"},
        {"id": "useful_files", "name": "Полезные файлы", "icon": "📂", "student_btn": "📂 Полезные файлы", "teacher_btn": "Полезные файлы"}
    ]

# ========== КЛАВИАТУРЫ ДЛЯ УЧЕНИКОВ ==========

def get_sections_keyboard():
    """Клавиатура с разделами математики"""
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
    """Клавиатура с категориями для ученика"""
    categories = get_material_categories()
    keyboard = []
    
    for cat in categories:
        keyboard.append([KeyboardButton(cat["student_btn"])])
    
    keyboard.append([KeyboardButton("« Назад")])
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def get_topics_keyboard(section_id):
    """Клавиатура с темами для выбранного раздела"""
    from database.db_manager import db
    topics = db.get_topics_by_section(section_id)
    
    keyboard = []
    row = []
    
    for topic in topics:
        # Для ЕГЭ Профиль добавляем номера заданий
        if section_id == "ege_profile" and "part" in topic:
            if topic["part"] == 1:
                btn_text = f"📌 {topic['name']}"
            else:
                btn_text = f"✍️ {topic['name']}"
        else:
            btn_text = f"{topic.get('icon', '📌')} {topic['name']}"
        
        row.append(KeyboardButton(btn_text))
        if len(row) == 2:
            keyboard.append(row)
            row = []
    
    if row:
        keyboard.append(row)
    
    keyboard.append([KeyboardButton("« Назад")])
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def get_school_classes_keyboard():
    """Клавиатура с классами для школьной программы"""
    keyboard = [
        [KeyboardButton("5️⃣ 5 Класс"), KeyboardButton("6️⃣ 6 Класс")],
        [KeyboardButton("7️⃣ 7 Класс"), KeyboardButton("8️⃣ 8 Класс")],
        [KeyboardButton("9️⃣ 9 Класс (ОГЭ)")],
        [KeyboardButton("🔟 10 Класс (ЕГЭ База)")],
        [KeyboardButton("1️⃣1️⃣ 11 Класс (ЕГЭ Профиль)")],
        [KeyboardButton("« Назад")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def get_quiz_levels_keyboard():
    """Клавиатура с уровнями квизов"""
    keyboard = [
        [KeyboardButton("🎯 5-8 классы")],
        [KeyboardButton("🎯 9 класс (ОГЭ)")],
        [KeyboardButton("🎯 10-11 класс (ЕГЭ База)")],
        [KeyboardButton("🎯 10-11 класс (ЕГЭ Профиль)")],
        [KeyboardButton("« Назад")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

# ========== КЛАВИАТУРЫ ДЛЯ УЧИТЕЛЯ ==========

def get_teacher_main_keyboard():
    """Упрощенное главное меню учителя"""
    keyboard = [
        [KeyboardButton("📤 Загрузить материал")],
        [KeyboardButton("🗑 Управление файлами")],
        [KeyboardButton("📋 Создать ДЗ"), KeyboardButton("📝 Заполнить прогресс")],
        [KeyboardButton("👥 Мои ученики"), KeyboardButton("📊 Статистика")],
        [KeyboardButton("✅ Проверить ДЗ")],  # Новая кнопка
        [KeyboardButton("👨‍🏫 Выйти из режима учителя")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def get_teacher_content_keyboard():
    """Клавиатура управления контентом"""
    keyboard = [
        [KeyboardButton("📤 Загрузить файл")],
        [KeyboardButton("🔗 Добавить ссылку")],
        [KeyboardButton("📹 Добавить видео")],
        [KeyboardButton("📊 Добавить квиз")],
        [KeyboardButton("« Назад")]
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

def get_teacher_categories_keyboard():
    """Клавиатура с категориями для учителя (те же категории)"""
    categories = get_material_categories()
    keyboard = []
    
    for cat in categories:
        keyboard.append([KeyboardButton(cat["teacher_btn"])])
    
    keyboard.append([KeyboardButton("« Назад")])
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

# ========== INLINE КЛАВИАТУРЫ ==========

def get_files_inline_keyboard(files, category, back_data):
    """Инлайн клавиатура для списка файлов"""
    keyboard = []
    for file in files[:10]:
        btn_text = f"📄 {file.get('title', 'Файл')[:30]}"
        callback_data = f"download_{file['id']}"
        keyboard.append([InlineKeyboardButton(btn_text, callback_data=callback_data)])
    
    keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data=f"back_{back_data}")])
    return InlineKeyboardMarkup(keyboard)

def get_quizzes_inline_keyboard(quizzes, level):
    """Инлайн клавиатура для квизов"""
    keyboard = []
    for quiz in quizzes:
        btn_text = f"📊 {quiz.get('title', 'Квиз')}"
        if quiz.get('url'):
            keyboard.append([InlineKeyboardButton(btn_text, url=quiz['url'])])
    
    keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data=f"back_quizzes_{level}")])
    return InlineKeyboardMarkup(keyboard)

def get_videos_inline_keyboard(videos, back_data):
    """Инлайн клавиатура для видео"""
    keyboard = []
    for video in videos[:10]:
        btn_text = f"📹 {video.get('title', 'Видео')[:30]}"
        if video.get('url'):
            keyboard.append([InlineKeyboardButton(btn_text, url=video['url'])])
    
    keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data=f"back_{back_data}")])
    return InlineKeyboardMarkup(keyboard)

__all__ = [
    'get_main_keyboard',
    'get_back_keyboard',
    'get_sections_keyboard',
    'get_student_categories_keyboard',
    'get_school_classes_keyboard',
    'get_quiz_levels_keyboard',
    'get_teacher_main_keyboard',
    'get_teacher_content_keyboard',
    'get_teacher_categories_keyboard',
    'get_files_inline_keyboard',
    'get_quizzes_inline_keyboard',
    'get_videos_inline_keyboard',
    'get_topics_keyboard',  # добавляем эту строку
    'get_topics_for_homework_keyboard',
    'get_material_categories'
]