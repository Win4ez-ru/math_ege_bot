import json
import os
from pathlib import Path
from datetime import datetime
from config.settings import ADMIN_ID

class Database:
    def __init__(self, file_path="math_bot_data.json"):
        self.file_path = file_path
        self.data = self.load()
    
    def load(self):
        if Path(self.file_path).exists():
            with open(self.file_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {
            "users": {},
            "sections": {},     # разделы: ege_base, ege_profile, oge, school
            "topics": {},       # темы по разделам
            "materials": [],    # все материалы
            "students": {},     # ученики
            "homework": {},     # домашние задания
            "progress": {}      # прогресс
        }
    
    def save(self):
        with open(self.file_path, 'w', encoding='utf-8') as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)
    
    # ===== Пользователи =====
    def get_user(self, user_id):
        return self.data["users"].get(str(user_id))
    
    def save_user(self, user_id, user_data):
        self.data["users"][str(user_id)] = user_data
        self.save()
    
    def is_admin(self, user_id):
        return user_id == ADMIN_ID
    
    # ===== Разделы математики =====
    def init_sections(self):
        """Инициализация разделов математики"""
        sections = [
            {"id": "ege_base", "name": "ЕГЭ База", "icon": "📐", "description": "ЕГЭ по математике базовый уровень", "order": 1},
            {"id": "ege_profile", "name": "ЕГЭ Профиль", "icon": "📈", "description": "ЕГЭ по математике профильный уровень", "order": 2},
            {"id": "oge", "name": "ОГЭ", "icon": "📏", "description": "ОГЭ по математике", "order": 3},
            {"id": "school", "name": "Школьная программа", "icon": "🎓", "description": "Математика 5-11 классы", "order": 4}
        ]
        
        for section in sections:
            if section["id"] not in self.data["sections"]:
                self.data["sections"][section["id"]] = section
        self.save()
        print("✅ Разделы математики инициализированы")
    
    def get_sections(self):
        return list(self.data["sections"].values())
    
    def get_section(self, section_id):
        return self.data["sections"].get(section_id)
    
    # ===== Темы по разделам =====
    def init_topics(self):
        """Инициализация тем для каждого раздела"""
        topics_data = {
            "ege_profile": [
                # Первая часть
                {"id": "ege_profile_1", "name": "Планиметрия (№1)", "part": 1, "order": 1, "icon": "📐"},
                {"id": "ege_profile_2", "name": "Векторы (№2)", "part": 1, "order": 2, "icon": "➡️"},
                {"id": "ege_profile_3", "name": "Стереометрия (№3)", "part": 1, "order": 3, "icon": "🧊"},
                {"id": "ege_profile_4_5", "name": "Теория вероятностей (№4, №5)", "part": 1, "order": 4, "icon": "🎲"},  # Объединено
                {"id": "ege_profile_6", "name": "Уравнения и системы (№6)", "part": 1, "order": 5, "icon": "⚖️"},
                {"id": "ege_profile_7", "name": "Алгебра и вычисления (№7)", "part": 1, "order": 6, "icon": "🔢"},
                {"id": "ege_profile_8_12", "name": "Производная (№8, №12)", "part": 1, "order": 7, "icon": "📈"},  # Объединено
                {"id": "ege_profile_9", "name": "Текстовые задачи (№9, №10)", "part": 1, "order": 8, "icon": "📝"},
                {"id": "ege_profile_11", "name": "Графики (№11)", "part": 1, "order": 9, "icon": "📊"},
                
                # Вторая часть
                {"id": "ege_profile_13", "name": "Уравнения (№13)", "part": 2, "order": 10, "icon": "⚖️"},
                {"id": "ege_profile_14", "name": "Стереометрия (№14)", "part": 2, "order": 11, "icon": "🧊"},
                {"id": "ege_profile_15", "name": "Неравенства (№15)", "part": 2, "order": 12, "icon": "≷"},
                {"id": "ege_profile_16", "name": "Экономика (№16)", "part": 2, "order": 13, "icon": "💰"},
                {"id": "ege_profile_17", "name": "Планиметрия (№17)", "part": 2, "order": 14, "icon": "📐"},
                {"id": "ege_profile_18", "name": "Параметр (№18)", "part": 2, "order": 15, "icon": "⚙️"},
                {"id": "ege_profile_19", "name": "Свойства чисел (№19)", "part": 2, "order": 16, "icon": "🔢"}
            ],
            "ege_base": [
                {"id": "ege_base_1", "name": "Алгебра", "order": 1, "icon": "🔢"},
                {"id": "ege_base_2", "name": "Геометрия", "order": 2, "icon": "📐"},
                {"id": "ege_base_3", "name": "Вероятность", "order": 3, "icon": "🎲"},
                {"id": "ege_base_4", "name": "Уравнения", "order": 4, "icon": "⚖️"},
                {"id": "ege_base_5", "name": "Неравенства", "order": 5, "icon": "≷"},
                {"id": "ege_base_6", "name": "Функции", "order": 6, "icon": "📈"},
                {"id": "ege_base_7", "name": "Текстовые задачи", "order": 7, "icon": "📝"},
                {"id": "ege_base_8", "name": "Производная", "order": 8, "icon": "📉"},
                {"id": "ege_base_9", "name": "Планиметрия", "order": 9, "icon": "📐"},
                {"id": "ege_base_10", "name": "Стереометрия", "order": 10, "icon": "🧊"},
                {"id": "ege_base_11", "name": "Графики", "order": 11, "icon": "📊"},
                {"id": "ege_base_12", "name": "Логарифмы", "order": 12, "icon": "📏"},
                {"id": "ege_base_13", "name": "Тригонометрия", "order": 13, "icon": "📐"},
                {"id": "ege_base_14", "name": "Производная и интегралы", "order": 14, "icon": "📈"},
                {"id": "ege_base_15", "name": "Экономические задачи", "order": 15, "icon": "💰"},
                {"id": "ege_base_16", "name": "Сложные задачи", "order": 16, "icon": "⭐"},
                {"id": "ege_base_17", "name": "Параметры", "order": 17, "icon": "⚙️"},
                {"id": "ege_base_18", "name": "Числа и свойства", "order": 18, "icon": "🔢"},
                {"id": "ege_base_19", "name": "Логика", "order": 19, "icon": "🧠"},
                {"id": "ege_base_20", "name": "Анализ", "order": 20, "icon": "📊"},
                {"id": "ege_base_21", "name": "Комбинаторика", "order": 21, "icon": "🔄"}
            ],
            "oge": [
                {"id": "oge_1", "name": "Числа и вычисления", "order": 1, "icon": "🔢"},
                {"id": "oge_2", "name": "Алгебраические выражения", "order": 2, "icon": "🔣"},
                {"id": "oge_3", "name": "Уравнения и неравенства", "order": 3, "icon": "⚖️"},
                {"id": "oge_4", "name": "Функции и графики", "order": 4, "icon": "📈"},
                {"id": "oge_5", "name": "Последовательности", "order": 5, "icon": "➡️"},
                {"id": "oge_6", "name": "Вероятность", "order": 6, "icon": "🎲"},
                {"id": "oge_7", "name": "Геометрия (планиметрия)", "order": 7, "icon": "📐"},
                {"id": "oge_8", "name": "Геометрия (окружность)", "order": 8, "icon": "⭕"},
                {"id": "oge_9", "name": "Геометрия (векторы)", "order": 9, "icon": "➡️"},
                {"id": "oge_10", "name": "Геометрия (площади)", "order": 10, "icon": "📏"},
                {"id": "oge_11", "name": "Текстовые задачи", "order": 11, "icon": "📝"},
                {"id": "oge_12", "name": "Анализ данных", "order": 12, "icon": "📊"},
                {"id": "oge_13", "name": "Практические задачи", "order": 13, "icon": "🔧"},
                {"id": "oge_14", "name": "Неравенства", "order": 14, "icon": "≷"},
                {"id": "oge_15", "name": "Стереометрия", "order": 15, "icon": "🧊"},
                {"id": "oge_16", "name": "Тригонометрия", "order": 16, "icon": "📐"},
                {"id": "oge_17", "name": "Производная", "order": 17, "icon": "📈"},
                {"id": "oge_18", "name": "Сложные задачи", "order": 18, "icon": "⭐"},
                {"id": "oge_19", "name": "Логические задачи", "order": 19, "icon": "🧠"}
            ],
            "school": [
                {"id": "school_5", "name": "5 класс - Натуральные числа", "class": 5, "order": 1, "icon": "5️⃣"},
                {"id": "school_6", "name": "6 класс - Дроби", "class": 6, "order": 2, "icon": "6️⃣"},
                {"id": "school_7_1", "name": "7 класс - Алгебра", "class": 7, "order": 3, "icon": "7️⃣"},
                {"id": "school_7_2", "name": "7 класс - Геометрия", "class": 7, "order": 4, "icon": "📐"},
                {"id": "school_8_1", "name": "8 класс - Алгебра", "class": 8, "order": 5, "icon": "8️⃣"},
                {"id": "school_8_2", "name": "8 класс - Геометрия", "class": 8, "order": 6, "icon": "📐"},
                {"id": "school_9_1", "name": "9 класс - Алгебра", "class": 9, "order": 7, "icon": "9️⃣"},
                {"id": "school_9_2", "name": "9 класс - Геометрия", "class": 9, "order": 8, "icon": "📐"},
                {"id": "school_10_1", "name": "10 класс - Алгебра", "class": 10, "order": 9, "icon": "🔟"},
                {"id": "school_10_2", "name": "10 класс - Геометрия", "class": 10, "order": 10, "icon": "📐"},
                {"id": "school_11_1", "name": "11 класс - Алгебра", "class": 11, "order": 11, "icon": "1️⃣1️⃣"},
                {"id": "school_11_2", "name": "11 класс - Геометрия", "class": 11, "order": 12, "icon": "📐"}
            ]
        }
        
        if "topics" not in self.data:
            self.data["topics"] = {}
        
        for section_id, topics in topics_data.items():
            if section_id not in self.data["topics"]:
                self.data["topics"][section_id] = []
            
            # Добавляем только новые темы
            existing_topic_ids = [t["id"] for t in self.data["topics"][section_id]]
            for topic in topics:
                if topic["id"] not in existing_topic_ids:
                    self.data["topics"][section_id].append(topic)
        
        self.save()
        print("✅ Темы для всех разделов инициализированы")
    
    def get_topics_by_section(self, section_id, part=None):
        """Получить темы по разделу"""
        topics = self.data.get("topics", {}).get(section_id, [])
        if part is not None:
            topics = [t for t in topics if t.get("part") == part]
        return sorted(topics, key=lambda x: x.get("order", 0))
    
    def get_topics_by_class(self, class_num):
        """Получить темы по классу для школьной программы"""
        topics = []
        for section_id, section_topics in self.data.get("topics", {}).items():
            if section_id == "school":
                for topic in section_topics:
                    if topic.get("class") == class_num:
                        topics.append(topic)
        return sorted(topics, key=lambda x: x.get("order", 0))
    
    # ===== Материалы =====
    def add_material(self, material_data):
        """Добавить материал"""
        if "materials" not in self.data:
            self.data["materials"] = []
        elif not isinstance(self.data["materials"], list):
            self.data["materials"] = []
        
        material_data["id"] = f"mat_{datetime.now().timestamp()}_{len(self.data['materials'])}"
        material_data["created_at"] = datetime.now().isoformat()
        material_data["downloads"] = 0
        
        self.data["materials"].append(material_data)
        self.save()
        return material_data["id"]

    def delete_material(self, material_id):
        """Удалить материал по ID"""
        if "materials" in self.data:
            for i, material in enumerate(self.data["materials"]):
                if material["id"] == material_id:
                    # Если есть файл на диске, удаляем его
                    if material.get("file_path") and os.path.exists(material["file_path"]):
                        try:
                            os.remove(material["file_path"])
                            print(f"✅ Файл удален: {material['file_path']}")
                        
                            # Проверяем, не пустая ли папка
                            folder = os.path.dirname(material["file_path"])
                            if os.path.exists(folder) and not os.listdir(folder):
                                os.rmdir(folder)
                                print(f"✅ Пустая папка удалена: {folder}")
                            
                        except Exception as e:
                            print(f"Ошибка при удалении файла: {e}")
                
                    # Удаляем из базы
                    deleted = self.data["materials"].pop(i)
                    self.save()
                    return deleted
        return None

    def get_materials_by_teacher(self, teacher_id):
        """Получить все материалы, загруженные учителем"""
        materials = []
        for m in self.data.get("materials", []):
            if m.get("uploaded_by") == teacher_id:
                materials.append(m)
        return sorted(materials, key=lambda x: x.get("created_at", ""), reverse=True)
    
    def get_materials_by_section(self, section_id, category=None):
        """Получить материалы по разделу"""
        materials = [m for m in self.data.get("materials", []) if m.get("section_id") == section_id]
        
        if category:
            materials = [m for m in materials if m.get("category") == category]
        
        return sorted(materials, key=lambda x: x.get("created_at", ""), reverse=True)
    
    def get_materials_by_category(self, category, section_id=None):
        """Получить материалы по категории"""
        materials = [m for m in self.data.get("materials", []) if m.get("category") == category]
        
        if section_id:
            materials = [m for m in materials if m.get("section_id") == section_id]
        
        return sorted(materials, key=lambda x: x.get("created_at", ""), reverse=True)
    
    def increment_downloads(self, material_id):
        """Увеличить счетчик скачиваний"""
        for material in self.data.get("materials", []):
            if material["id"] == material_id:
                material["downloads"] = material.get("downloads", 0) + 1
                self.save()
                return True
        return False
    
    # ===== Ученики =====
    def add_student(self, user_id, user_data):
        self.data["students"][str(user_id)] = user_data
        self.save()
    
    def get_students(self):
        return list(self.data["students"].values())
    
    def get_student(self, student_id):
        return self.data["students"].get(str(student_id))
    
    # ===== Прогресс =====
    def add_progress(self, student_id, section_id, topic, grade, comment=""):
        if "progress" not in self.data:
            self.data["progress"] = {}
        
        if str(student_id) not in self.data["progress"]:
            self.data["progress"][str(student_id)] = []
        
        record = {
            "section_id": section_id,
            "topic": topic,
            "grade": grade,
            "comment": comment,
            "date": datetime.now().isoformat()
        }
        self.data["progress"][str(student_id)].append(record)
        self.save()
        return record
    
    def get_student_progress(self, student_id):
        return self.data["progress"].get(str(student_id), [])

    # ===== Домашние задания с файлами =====
    def create_homework(self, homework_data):
        """Создать домашнее задание с возможностью прикреплять файлы"""
        if "homework" not in self.data:
            self.data["homework"] = {}
        
        homework_id = f"hw_{datetime.now().timestamp()}"
        homework_data["id"] = homework_id
        homework_data["created_at"] = datetime.now().isoformat()
        homework_data["status"] = "active"
        homework_data["files"] = []  # для файлов самого задания
        homework_data["submissions"] = {}  # ответы учеников
        
        self.data["homework"][homework_id] = homework_data
        self.save()
        return homework_id

    def add_homework_file(self, homework_id, file_data):
        """Добавить файл к домашнему заданию"""
        if homework_id in self.data.get("homework", {}):
            if "files" not in self.data["homework"][homework_id]:
                self.data["homework"][homework_id]["files"] = []
            
            self.data["homework"][homework_id]["files"].append(file_data)
            self.save()
            return True
        return False

    def submit_homework_answer(self, homework_id, student_id, answer_data):
        """Отправить ответ на домашнее задание"""
        if homework_id in self.data.get("homework", {}):
            if "submissions" not in self.data["homework"][homework_id]:
                self.data["homework"][homework_id]["submissions"] = {}
            
            if str(student_id) not in self.data["homework"][homework_id]["submissions"]:
                self.data["homework"][homework_id]["submissions"][str(student_id)] = []
            
            answer_data["submitted_at"] = datetime.now().isoformat()
            self.data["homework"][homework_id]["submissions"][str(student_id)].append(answer_data)
            self.save()
            return True
        return False

    def get_homework_by_id(self, homework_id):
        """Получить домашнее задание по ID"""
        return self.data.get("homework", {}).get(homework_id)

    def get_homework_for_student(self, student_id):
        """Получить все ДЗ для ученика"""
        homework_list = []
        for hw_id, hw in self.data.get("homework", {}).items():
            if student_id in hw.get("student_ids", []):
                # Добавляем информацию о том, отправлял ли ученик ответ
                hw_copy = hw.copy()
                hw_copy["has_submitted"] = str(student_id) in hw.get("submissions", {})
                hw_copy["submissions_count"] = len(hw.get("submissions", {}).get(str(student_id), []))
                homework_list.append(hw_copy)
        return sorted(homework_list, key=lambda x: x.get("created_at", ""), reverse=True)

    def get_homeworks_with_submissions(self):
        """Получить все ДЗ, на которые есть ответы"""
        homeworks_with_answers = []
        
        for hw_id, hw in self.data.get("homework", {}).items():
            submissions = hw.get("submissions", {})
            if submissions:  # Если есть ответы
                # Для каждого ученика, который отправил ответ
                for student_id, answers in submissions.items():
                    if answers:  # Если есть файлы
                        homeworks_with_answers.append({
                            "homework_id": hw_id,
                            "homework_title": hw.get("title"),
                            "section_name": hw.get("section_name"),
                            "student_id": int(student_id),
                            "answers": answers,
                            "submitted_at": answers[-1].get("submitted_at")  # время последнего ответа
                        })
        
        # Сортируем по времени (сначала новые)
        return sorted(homeworks_with_answers, 
                    key=lambda x: x.get("submitted_at", ""), 
                    reverse=True)

    def get_student_submissions(self, homework_id, student_id):
        """Получить все ответы ученика на конкретное ДЗ"""
        homework = self.get_homework_by_id(homework_id)
        if homework:
            return homework.get("submissions", {}).get(str(student_id), [])
        return []

    def grade_homework(self, homework_id, student_id, grade, comment=""):
        """Поставить оценку за ДЗ и добавить в прогресс"""
        # Получаем информацию о ДЗ
        homework = self.get_homework_by_id(homework_id)
        if not homework:
            return False
        
        # Добавляем запись в прогресс
        self.add_progress(
            student_id=student_id,
            section_id=homework.get("section_id"),
            topic=f"ДЗ: {homework.get('title')}",
            grade=grade,
            comment=comment
        )
        
        # Отмечаем ДЗ как проверенное (можно добавить поле в homework)
        if "graded" not in homework:
            homework["graded"] = {}
        
        homework["graded"][str(student_id)] = {
            "grade": grade,
            "comment": comment,
            "graded_at": datetime.now().isoformat()
        }
        
        self.save()
        return True

# Глобальный экземпляр БД
db = Database()
db.init_sections()
db.init_topics()