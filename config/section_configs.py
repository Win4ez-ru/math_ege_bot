"""
Конфигурации для разных разделов математики
"""

# ========== КОНФИГУРАЦИЯ РАЗДЕЛОВ ==========

# ЕГЭ Профиль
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

# ЕГЭ База
EGE_BASE_CONFIG = {
    "id": "ege_base",
    "name": "ЕГЭ База",
    "icon": "📐",
    "quiz_config": {
        "type": "by_category",
        "categories": [
            {
                "name": "Алгебра",
                "icon": "🔢",
                "topics": [
                    {"id": "ege_base_text", "name": "📝 Текстовые задачи (20)", "icon": "📝"},
                    {"id": "ege_base_derivative", "name": "📈 Производная (7)", "icon": "📈"},
                    {"id": "ege_base_probability", "name": "🎲 Вероятность (5, 21)", "icon": "🎲"},
                    {"id": "ege_base_everyday", "name": "💰 Житейская математика (1, 6, 15)", "icon": "💰"},
                    {"id": "ege_base_equations", "name": "⚖️ Уравнения (17, 18)", "icon": "⚖️"},
                    {"id": "ege_base_calculations", "name": "🧮 Вычисления (2, 3, 14, 16)", "icon": "🧮"},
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
            {"id": "oge_1", "name": "Числа и вычисления", "icon": "🔢"},
            {"id": "oge_2", "name": "Алгебраические выражения", "icon": "🔣"},
            {"id": "oge_3", "name": "Уравнения и неравенства", "icon": "⚖️"},
            {"id": "oge_4", "name": "Функции и графики", "icon": "📈"},
            {"id": "oge_5", "name": "Последовательности", "icon": "➡️"},
            {"id": "oge_6", "name": "Вероятность", "icon": "🎲"},
            {"id": "oge_7", "name": "Геометрия (планиметрия)", "icon": "📐"},
            {"id": "oge_8", "name": "Геометрия (окружность)", "icon": "⭕"},
            {"id": "oge_9", "name": "Геометрия (векторы)", "icon": "➡️"},
            {"id": "oge_10", "name": "Геометрия (площади)", "icon": "📏"},
            {"id": "oge_11", "name": "Текстовые задачи", "icon": "📝"},
            {"id": "oge_12", "name": "Анализ данных", "icon": "📊"},
            {"id": "oge_13", "name": "Практические задачи", "icon": "🔧"},
            {"id": "oge_14", "name": "Неравенства", "icon": "≷"},
            {"id": "oge_15", "name": "Стереометрия", "icon": "🧊"},
            {"id": "oge_16", "name": "Тригонометрия", "icon": "📐"},
            {"id": "oge_17", "name": "Производная", "icon": "📈"},
            {"id": "oge_18", "name": "Сложные задачи", "icon": "⭐"},
            {"id": "oge_19", "name": "Логические задачи", "icon": "🧠"},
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
                "class": "5-6",
                "name": "5-6 классы",
                "icon": "5️⃣6️⃣",
                "categories": [
                    {
                        "name": "Алгебра",
                        "icon": "🔢",
                        "topics": [
                            {"id": "school_5_algebra", "name": "Натуральные числа", "icon": "5️⃣"},
                            {"id": "school_5_equations", "name": "Уравнения", "icon": "⚖️"},
                            {"id": "school_6_algebra", "name": "Дроби", "icon": "6️⃣"},
                            {"id": "school_6_equations", "name": "Пропорции", "icon": "⚖️"},
                        ]
                    },
                    {
                        "name": "Геометрия",
                        "icon": "📐",
                        "topics": [
                            {"id": "school_5_geometry", "name": "Простейшие фигуры", "icon": "📏"},
                            {"id": "school_6_geometry", "name": "Площади", "icon": "📐"},
                        ]
                    }
                ]
            },
            {
                "class": "7-8",
                "name": "7-8 классы",
                "icon": "7️⃣8️⃣",
                "categories": [
                    {
                        "name": "Алгебра",
                        "icon": "🔢",
                        "topics": [
                            {"id": "school_7_algebra", "name": "Формулы сокращенного умножения", "icon": "🔣"},
                            {"id": "school_7_equations", "name": "Системы уравнений", "icon": "⚖️"},
                            {"id": "school_8_algebra", "name": "Квадратные уравнения", "icon": "⚖️"},
                            {"id": "school_8_functions", "name": "Функции", "icon": "📈"},
                        ]
                    },
                    {
                        "name": "Геометрия",
                        "icon": "📐",
                        "topics": [
                            {"id": "school_7_geometry", "name": "Треугольники", "icon": "📐"},
                            {"id": "school_8_geometry", "name": "Четырехугольники", "icon": "📏"},
                            {"id": "school_8_circle", "name": "Окружность", "icon": "⭕"},
                        ]
                    }
                ]
            },
            {
                "class": "9",
                "name": "9 класс",
                "icon": "9️⃣",
                "categories": [
                    {
                        "name": "Алгебра",
                        "icon": "🔢",
                        "topics": [
                            {"id": "school_9_algebra", "name": "Прогрессии", "icon": "➡️"},
                            {"id": "school_9_equations", "name": "Неравенства", "icon": "≷"},
                        ]
                    },
                    {
                        "name": "Геометрия",
                        "icon": "📐",
                        "topics": [
                            {"id": "school_9_geometry", "name": "Векторы", "icon": "➡️"},
                            {"id": "school_9_trigonometry", "name": "Тригонометрия", "icon": "📐"},
                        ]
                    }
                ]
            },
            {
                "class": "10-11",
                "name": "10-11 классы",
                "icon": "🔟1️⃣1️⃣",
                "categories": [
                    {
                        "name": "Алгебра",
                        "icon": "🔢",
                        "topics": [
                            {"id": "school_10_algebra", "name": "Степени", "icon": "🔢"},
                            {"id": "school_11_algebra", "name": "Логарифмы", "icon": "📊"},
                            {"id": "school_11_derivatives", "name": "Производная", "icon": "📈"},
                        ]
                    },
                    {
                        "name": "Геометрия",
                        "icon": "📐",
                        "topics": [
                            {"id": "school_10_geometry", "name": "Стереометрия", "icon": "🧊"},
                            {"id": "school_11_geometry", "name": "Объемы", "icon": "🧊"},
                        ]
                    }
                ]
            }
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