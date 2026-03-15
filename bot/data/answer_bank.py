"""
База ответов для квизов
"""

# Основная база ответов (оставляем как есть)
ANSWER_BANK = {
    "calculations": {
        "name": "Вычисления",
        "answers": [
            "1", "2", "3", "4", "5", "6", "7", "8", "9", "10",
            "0", "0.5", "1.5", "2.5", "3.5", "4.5", 
            "0.25", "0.75", "0.2", "0.4", "0.6", "0.8",
            "12", "15", "20", "25", "30", "36", "42", "48", "50", "60", "64", "72", "81", "90", "100",
            "1.2", "2.4", "3.6", "4.8", "5.5", "6.5", "7.5", "8.5", "9.5"
        ]
    },
    "equations": {
        "name": "Уравнения",
        "answers": [
            "-1", "0", "1", "2", "-2", "3", "-3", "4", "-4", 
            "5", "-5", "6", "-6", "7", "-7", "8", "-8",
            "нет корней", "любое число", "x = 0", "x = 1", "x = -1",
            "±1", "±2", "±3", "±4", "±√2", "±√3", "±√5"
        ]
    },
    "probability": {
        "name": "Вероятность",
        "answers": [
            "0.1", "0.2", "0.25", "0.3", "0.4", "0.5", "0.6", 
            "0.75", "0.8", "0.9", "1", "0.15", "0.35", "0.45",
            "0.55", "0.65", "0.85", "0.95", "1/2", "1/3", "1/4",
            "1/5", "1/6", "1/8", "2/3", "3/4", "5/6"
        ]
    },
    "derivatives": {
        "name": "Производная",
        "answers": [
            "-1", "0", "1", "2", "-2", "3", "-3", "4", "-4", 
            "5", "-5", "6", "-6", "7", "-7",
            "max", "min", "точка максимума", "точка минимума",
            "возрастает", "убывает", "экстремум"
        ]
    },
    "geometry": {
        "name": "Геометрия",
        "answers": [
            "1", "2", "3", "4", "5", "6", "7", "8", "9", "10",
            "12", "16", "18", "24", "36", "48", "64", "72", "81",
            "√2", "√3", "√5", "2√2", "2√3", "3√2", "3√3",
            "π", "π/2", "π/3", "π/4", "π/6", "2π", "3π"
        ]
    },
    "trigonometry": {
        "name": "Тригонометрия",
        "answers": [
            "0", "1", "-1", "1/2", "-1/2", "√2/2", "-√2/2", 
            "√3/2", "-√3/2", "√3", "-√3", "√3/3", "-√3/3",
            "π/6", "π/4", "π/3", "π/2", "π", "2π",
            "5π/6", "7π/6", "11π/6", "3π/4", "5π/4", "4π/3", "5π/3"
        ]
    },
    "text_tasks": {
        "name": "Текстовые задачи",
        "answers": [
            "10", "12", "15", "18", "20", "24", "25", "30", "36", "40",
            "45", "48", "50", "54", "60", "64", "72", "75", "80", "90", "100",
            "120", "125", "150", "180", "200", "240", "250", "300", "360", "400"
        ]
    },
    "graphs": {
        "name": "Графики",
        "answers": [
            "1", "2", "3", "4", "5", "6", "7", "8", "9", "10",
            "-1", "-2", "-3", "-4", "-5",
            "возрастает", "убывает", "постоянна",
            "max", "min", "перегиб"
        ]
    },
    "vectors": {
        "name": "Векторы",
        "answers": [
            "1", "2", "3", "4", "5", "6", "7", "8", "9", "10",
            "0", "-1", "-2", "-3", "-4", "-5",
            "√2", "√3", "√5", "2√2", "2√3", "3√2", "3√3"
        ]
    },
    "economics": {
        "name": "Экономика",
        "answers": [
            "10%", "12%", "15%", "20%", "25%", "30%", "50%",
            "100000", "200000", "500000", "1000000",
            "1.1", "1.2", "1.5", "2", "2.5", "3"
        ]
    },
    "parameter": {
        "name": "Параметр",
        "answers": [
            "a > 0", "a < 0", "a = 0", "a ≥ 0", "a ≤ 0",
            "a = 1", "a = -1", "a = 2", "a = -2",
            "a ∈ (-∞, 0)", "a ∈ (0, ∞)", "a ∈ [0, 1]"
        ]
    },
    "number_properties": {
        "name": "Свойства чисел",
        "answers": [
            "2", "3", "5", "7", "11", "13", "17", "19", "23", "29",
            "4", "6", "8", "9", "10", "12", "14", "15", "16", "18",
            "четное", "нечетное", "простое", "составное"
        ]
    },
    "inequalities": {
        "name": "Неравенства",
        "answers": [
            "x > 0", "x < 0", "x ≥ 0", "x ≤ 0",
            "x > 1", "x < 1", "x ≥ 1", "x ≤ 1",
            "(-∞, 0)", "(0, ∞)", "(-∞, 1)", "(1, ∞)",
            "[0, ∞)", "(-∞, 0]", "[1, ∞)", "(-∞, 1]"
        ]
    }
}

# ===== ИСПРАВЛЕННЫЙ МАППИНГ =====
# Используем ID из db_manager.py

TOPIC_TO_BANK = {
    # ===== ЕГЭ ПРОФИЛЬ - ПЕРВАЯ ЧАСТЬ =====
    "ege_profile_1": "geometry",          # Планиметрия (1)
    "ege_profile_2": "vectors",            # Векторы (2)
    "ege_profile_3": "geometry",           # Стереометрия (3)
    "ege_profile_4_5": "probability",      # Теория вероятностей (4,5)
    "ege_profile_6": "equations",          # Уравнения и системы (6)
    "ege_profile_7": "calculations",       # Алгебра и вычисления (7)
    "ege_profile_8_12": "derivatives",     # Производная (8,12)
    "ege_profile_9": "text_tasks",         # Текстовые задачи (9,10)
    "ege_profile_11": "graphs",            # Графики (11)
    
    # ===== ЕГЭ ПРОФИЛЬ - ВТОРАЯ ЧАСТЬ =====
    "ege_profile_13": "equations",         # Уравнения (13)
    "ege_profile_14": "geometry",          # Стереометрия (14)
    "ege_profile_15": "inequalities",      # Неравенства (15)
    "ege_profile_16": "economics",         # Экономика (16)
    "ege_profile_17": "geometry",          # Планиметрия (17)
    "ege_profile_18": "parameter",         # Параметр (18)
    "ege_profile_19": "number_properties", # Свойства чисел (19)
    
    # ===== ЕГЭ БАЗА - АРИФМЕТИКА И ВЫЧИСЛЕНИЯ =====
    "ege_base_text": "text_tasks",         # Текстовые задачи (20)
    "ege_base_derivative": "derivatives",  # Производная (7)
    "ege_base_probability": "probability", # Вероятность и логика (5,21)
    "ege_base_everyday": "calculations",   # Житейская математика (1,6,15)
    "ege_base_equations": "equations",     # Уравнения и неравенства (17,18)
    "ege_base_calculations": "calculations", # Вычисления (2,3,14,16)
    
    # ===== ЕГЭ БАЗА - ГЕОМЕТРИЯ =====
    "ege_base_stereometry": "geometry",    # Стереометрия (11,13)
    "ege_base_planimetry": "geometry",     # Планиметрия (8,9,12)
    
    # ===== ОГЭ =====
    "oge_1": "calculations",               # Числа и вычисления
    "oge_2": "calculations",               # Алгебраические выражения
    "oge_3": "equations",                  # Уравнения и неравенства
    "oge_4": "graphs",                     # Функции и графики
    "oge_5": "calculations",               # Последовательности
    "oge_6": "probability",                # Вероятность
    "oge_7": "geometry",                   # Геометрия (планиметрия)
    "oge_8": "geometry",                   # Геометрия (окружность)
    "oge_9": "vectors",                    # Геометрия (векторы)
    "oge_10": "geometry",                  # Геометрия (площади)
    "oge_11": "text_tasks",                # Текстовые задачи
    "oge_12": "calculations",               # Анализ данных
    "oge_13": "calculations",               # Практические задачи
    "oge_14": "inequalities",               # Неравенства
    "oge_15": "geometry",                   # Стереометрия
    "oge_16": "trigonometry",               # Тригонометрия
    "oge_17": "derivatives",                # Производная
    "oge_18": "calculations",               # Сложные задачи
    "oge_19": "number_properties",          # Логические задачи
    
    # ===== ШКОЛЬНАЯ ПРОГРАММА - 5-6 КЛАССЫ =====
    "school_5_algebra": "calculations",     # 5 класс алгебра
    "school_5_equations": "equations",      # 5 класс уравнения
    "school_5_geometry": "geometry",        # 5 класс геометрия
    "school_6_algebra": "calculations",     # 6 класс алгебра
    "school_6_equations": "equations",      # 6 класс уравнения
    "school_6_geometry": "geometry",        # 6 класс геометрия
    
    # ===== ШКОЛЬНАЯ ПРОГРАММА - 7-8 КЛАССЫ =====
    "school_7_algebra": "calculations",     # 7 класс алгебра
    "school_7_equations": "equations",      # 7 класс уравнения
    "school_7_geometry": "geometry",        # 7 класс геометрия
    "school_8_algebra": "equations",        # 8 класс алгебра
    "school_8_functions": "graphs",         # 8 класс функции
    "school_8_geometry": "geometry",        # 8 класс геометрия
    "school_8_circle": "geometry",          # 8 класс окружность
    
    # ===== ШКОЛЬНАЯ ПРОГРАММА - 9 КЛАСС =====
    "school_9_algebra": "calculations",     # 9 класс алгебра
    "school_9_equations": "equations",      # 9 класс уравнения
    "school_9_geometry": "geometry",        # 9 класс геометрия
    "school_9_trigonometry": "trigonometry", # 9 класс тригонометрия
    
    # ===== ШКОЛЬНАЯ ПРОГРАММА - 10-11 КЛАССЫ =====
    "school_10_algebra": "calculations",    # 10 класс алгебра
    "school_10_geometry": "geometry",       # 10 класс геометрия
    "school_10_trigonometry": "trigonometry", # 10 класс тригонометрия
    "school_11_algebra": "calculations",    # 11 класс алгебра
    "school_11_derivatives": "derivatives", # 11 класс производная
    "school_11_geometry": "geometry",       # 11 класс геометрия
}

def get_bank_for_topic(topic_id):
    """Получить базу ответов для темы"""
    bank_key = TOPIC_TO_BANK.get(topic_id, "calculations")
    return ANSWER_BANK.get(bank_key, ANSWER_BANK["calculations"])

def add_answer_to_bank(bank_key, answer):
    """Добавить ответ в базу"""
    if bank_key in ANSWER_BANK:
        if answer not in ANSWER_BANK[bank_key]["answers"]:
            ANSWER_BANK[bank_key]["answers"].append(answer)
            # Сортируем для удобства
            try:
                ANSWER_BANK[bank_key]["answers"].sort(key=lambda x: float(x) if x.replace('.','').replace('-','').isdigit() else x)
            except:
                ANSWER_BANK[bank_key]["answers"].sort()
            print(f"✅ Новый ответ '{answer}' добавлен в базу {bank_key}")
            return True
    return False