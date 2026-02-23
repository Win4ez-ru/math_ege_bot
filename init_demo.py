#!/usr/bin/env python3
from database.db_manager import db
from datetime import datetime
import os

print("🚀 Загрузка демо-данных для математики...")  # Исправлено: было print=, стало print(

# Убедимся, что materials это список
if "materials" not in db.data:
    db.data["materials"] = []
elif not isinstance(db.data["materials"], list):
    db.data["materials"] = list(db.data["materials"].values()) if isinstance(db.data["materials"], dict) else []

# Добавляем материалы для разных разделов
demo_materials = [
    # ЕГЭ База
    {
        "title": "ЕГЭ База - Справочные материалы.pdf",
        "section_id": "ege_base",
        "section_name": "ЕГЭ База",
        "category": "theory",
        "type": "file",
        "file_size": 2048000
    },
    {
        "title": "ЕГЭ База - Тренировочные варианты.pdf",
        "section_id": "ege_base",
        "section_name": "ЕГЭ База",
        "category": "task_collections",
        "type": "file",
        "file_size": 5120000
    },
    
    # ЕГЭ Профиль
    {
        "title": "ЕГЭ Профиль - Все формулы.pdf",
        "section_id": "ege_profile",
        "section_name": "ЕГЭ Профиль",
        "category": "theory",
        "type": "file",
        "file_size": 3072000
    },
    {
        "title": "ЕГЭ Профиль - Сборник задач.pdf",
        "section_id": "ege_profile",
        "section_name": "ЕГЭ Профиль",
        "category": "task_collections",
        "type": "file",
        "file_size": 6144000
    },
    
    # ОГЭ
    {
        "title": "ОГЭ - Справочник по алгебре.pdf",
        "section_id": "oge",
        "section_name": "ОГЭ",
        "category": "theory",
        "type": "file",
        "file_size": 2560000
    },
    {
        "title": "ОГЭ - 50 вариантов.pdf",
        "section_id": "oge",
        "section_name": "ОГЭ",
        "category": "task_collections",
        "type": "file",
        "file_size": 8192000
    },
    
    # Школьная программа
    {
        "title": "5 класс - Дроби.pdf",
        "section_id": "school",
        "section_name": "Школьная программа",
        "category": "school_program",
        "subcategory": "class_5",
        "type": "file",
        "file_size": 1536000
    },
    {
        "title": "6 класс - Пропорции.pdf",
        "section_id": "school",
        "section_name": "Школьная программа",
        "category": "school_program",
        "subcategory": "class_6",
        "type": "file",
        "file_size": 1792000
    },
    {
        "title": "7 класс - Алгебра.pdf",
        "section_id": "school",
        "section_name": "Школьная программа",
        "category": "school_program",
        "subcategory": "class_7",
        "type": "file",
        "file_size": 2048000
    },
    {
        "title": "8 класс - Геометрия.pdf",
        "section_id": "school",
        "section_name": "Школьная программа",
        "category": "school_program",
        "subcategory": "class_8",
        "type": "file",
        "file_size": 2304000
    },
    {
        "title": "9 класс - Подготовка к ОГЭ.pdf",
        "section_id": "school",
        "section_name": "Школьная программа",
        "category": "school_program",
        "subcategory": "class_9",
        "type": "file",
        "file_size": 3584000
    },
    {
        "title": "10 класс - Алгебра и начала анализа.pdf",
        "section_id": "school",
        "section_name": "Школьная программа",
        "category": "school_program",
        "subcategory": "class_10",
        "type": "file",
        "file_size": 2816000
    },
    {
        "title": "11 класс - Подготовка к ЕГЭ.pdf",
        "section_id": "school",
        "section_name": "Школьная программа",
        "category": "school_program",
        "subcategory": "class_11",
        "type": "file",
        "file_size": 4096000
    },
    
    # Квизы
    {
        "title": "Формулы сокращенного умножения",
        "section_id": "ege_profile",
        "section_name": "ЕГЭ Профиль",
        "category": "quizzes",
        "url": "https://quizlet.com/ru/123456789/",
        "level": "ege_profile",
        "type": "quiz"
    },
    {
        "title": "Производные",
        "section_id": "ege_profile",
        "section_name": "ЕГЭ Профиль",
        "category": "quizzes",
        "url": "https://quizlet.com/ru/123456790/",
        "level": "ege_profile",
        "type": "quiz"
    },
    {
        "title": "Степени и корни",
        "section_id": "oge",
        "section_name": "ОГЭ",
        "category": "quizzes",
        "url": "https://quizlet.com/ru/123456791/",
        "level": "9",
        "type": "quiz"
    },
    
    # Видео
    {
        "title": "Разбор задания 12 ЕГЭ Профиль",
        "section_id": "ege_profile",
        "section_name": "ЕГЭ Профиль",
        "category": "videos",
        "url": "https://youtube.com/watch?v=example1",
        "type": "video"
    },
    {
        "title": "Разбор задания 15 ЕГЭ Профиль",
        "section_id": "ege_profile",
        "section_name": "ЕГЭ Профиль",
        "category": "videos",
        "url": "https://youtube.com/watch?v=example2",
        "type": "video"
    }
]

for material in demo_materials:
    material["id"] = f"demo_{datetime.now().timestamp()}_{len(db.data['materials'])}"
    material["created_at"] = datetime.now().isoformat()
    material["downloads"] = 0
    
    db.data["materials"].append(material)

db.save()
print(f"✅ Добавлено {len(demo_materials)} демо-материалов")
print(f"📁 Всего материалов: {len(db.data.get('materials', []))}")
print(f"\n📊 По разделам:")
for section in db.get_sections():
    count = len([m for m in db.data.get('materials', []) if m.get('section_id') == section['id']])
    print(f"  {section['icon']} {section['name']}: {count} материалов")