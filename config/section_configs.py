"""
Конфигурации для разных разделов математики
"""

# ========== КОНФИГУРАЦИЯ РАЗДЕЛОВ ==========

# ЕГЭ База
EGE_BASE_CONFIG = {
    "id": "ege_base",
    "name": "ЕГЭ База",
    "icon": "📐",
    "quiz_config": {
        "type": "by_category",
        "categories": [
            {
                "name": "Арифметика и вычисления",
                "icon": "🔢",
                "topics": [
                    {"id": "ege_base_calculations", "name": "🧮 Вычисления (2, 3, 14, 16)", "icon": "🧮"},
                    {"id": "ege_base_everyday", "name": "💰 Житейская математика (1, 6, 15)", "icon": "💰"},
                    {"id": "ege_base_derivative", "name": "📈 Производная (7)", "icon": "📈"},
                    {"id": "ege_base_probability", "name": "🎲 Вероятность и логика (5, 21)", "icon": "🎲"},
                    {"id": "ege_base_equations", "name": "⚖️ Уравнения и неравенства (17, 18)", "icon": "⚖️"},
                    {"id": "ege_base_text", "name": "📝 Текстовые задачи (20)", "icon": "📝"},
                ]
            },
            {
                "name": "Геометрия",
                "icon": "📐",
                "topics": [
                    {"id": "ege_base_planimetry", "name": "📏 Планиметрия (8, 9, 12)", "icon": "📏"},
                    {"id": "ege_base_stereometry", "name": "🧊 Стереометрия (11, 13)", "icon": "🧊"},
                ]
            }
        ]
    }
}

# ОГЭ
OGE_CONFIG = {
    "id": "oge",
    "name": "ОГЭ",
    "icon": "📏",
    "quiz_config": {
        "type": "simple",
        "topics": [
            {"id": "oge_1_5", "name": "1-5", "icon": "1️⃣"},
            {"id": "oge_6_8", "name": "Числа и вычисления (6-8)", "icon": "🔢"},
            {"id": "oge_8_9", "name": "Алгебраические выражения и уравнения (8-9)", "icon": "🔣"},
            {"id": "oge_10_11", "name": "Функции и вероятности (10-11)", "icon": "📈"},
            {"id": "oge_13_14", "name": "Неравенства и прогрессии (13-14)", "icon": "≷"},
            {"id": "oge_15_16", "name": "Треугольники и окружности (15-16)", "icon": "📐"},
            {"id": "oge_17_18", "name": "Четырехугольники и фигуры на решетке (17-18)", "icon": "🔷"},
            {"id": "oge_20_21", "name": "Уравнения, неравенства и текстовые задачи (20-21)", "icon": "📝"},
            {"id": "oge_22_23", "name": "Функции и геометрия (22-23)", "icon": "📊"},
            {"id": "oge_24_25", "name": "Сложные задачи (24-25)", "icon": "⭐"},
        ]
    }
}

# Школьная программа
SCHOOL_CONFIG = {
    "id": "school",
    "name": "Школьная программа",
    "icon": "🎓",
    "quiz_config": {
        "type": "by_class_with_categories",
        "classes": [
            {
                "name": "5-6 классы",
                "icon": "5️⃣6️⃣",
                "categories": [
                    {"name": "Алгебра", "icon": "🔢", 
                     "topics": [{"id": "school_5_6_algebra", "name": "🔢 Алгебра (5-6)", "icon": "5️⃣6️⃣"}]},
                    {"name": "Геометрия", "icon": "📐",
                     "topics": [{"id": "school_5_6_geometry", "name": "📐 Геометрия (5-6)", "icon": "📐"}]}
                ]
            },
            {
                "name": "7-8 классы",
                "icon": "7️⃣8️⃣",
                "categories": [
                    {"name": "Алгебра", "icon": "🔢",
                     "topics": [{"id": "school_7_8_algebra", "name": "🔢 Алгебра (7-8)", "icon": "7️⃣8️⃣"}]},
                    {"name": "Геометрия", "icon": "📐",
                     "topics": [{"id": "school_7_8_geometry", "name": "📐 Геометрия (7-8)", "icon": "📐"}]}
                ]
            }
        ]
    }
}

# ЕГЭ Профиль (оставляем как есть)
EGE_PROFILE_CONFIG = {
    "id": "ege_profile",
    "name": "ЕГЭ Профиль",
    "icon": "📈",
    "quiz_config": {
        "type": "complex",
        "has_first_part": True,
        "first_part_topics": [
            {"id": "quiz_part1_1", "name": "1️⃣ Задание 1 (Планиметрия)", "icon": "📐"},
            {"id": "quiz_part1_2", "name": "2️⃣ Задание 2 (Векторы)", "icon": "➡️"},
            {"id": "quiz_part1_3", "name": "3️⃣ Задание 3 (Стереометрия)", "icon": "🧊"},
            {"id": "quiz_part1_4", "name": "4️⃣ Задание 4-5 (Вероятность)", "icon": "🎲"},
            {"id": "quiz_part1_6", "name": "5️⃣ Задание 6 (Уравнения)", "icon": "⚖️"},
            {"id": "quiz_part1_7", "name": "6️⃣ Задание 7 (Вычисления)", "icon": "🧮"},
            {"id": "quiz_part1_8", "name": "7️⃣ Задание 8 (Производная)", "icon": "📈"},
            {"id": "quiz_part1_9", "name": "8️⃣ Задание 9-10 (Текстовые)", "icon": "📝"},
            {"id": "quiz_part1_11", "name": "9️⃣ Задание 11 (Графики)", "icon": "📊"},
            {"id": "quiz_part1_12", "name": "🔟 Задание 12 (Производная)", "icon": "📉"},
        ],
        "separate_topics": [
            {"id": "quiz_graphs", "name": "📈 Графики функций", "icon": "📈"},
            {"id": "quiz_trigonometry", "name": "📐 Тригонометрия", "icon": "📐"},
            {"id": "quiz_planimetry", "name": "📏 Планиметрия", "icon": "📏"},
            {"id": "quiz_stereometry", "name": "🧊 Стереометрия", "icon": "🧊"},
        ]
    }
}

# Словарь всех конфигураций
SECTION_CONFIGS = {
    "ege_profile": EGE_PROFILE_CONFIG,
    "ege_base": EGE_BASE_CONFIG,
    "oge": OGE_CONFIG,
    "school": SCHOOL_CONFIG,
}

# Конфигурация по умолчанию
DEFAULT_CONFIG = {
    "quiz_config": {
        "type": "simple",
        "topics": []
    }
}

def get_section_config(section_id):
    """Получить конфигурацию раздела"""
    return SECTION_CONFIGS.get(section_id, DEFAULT_CONFIG)
