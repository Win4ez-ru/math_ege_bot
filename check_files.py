#!/usr/bin/env python3
from database.db_manager import db
import os

print("📊 Проверка загруженных файлов:")
print("=" * 50)

materials = db.data.get("materials", [])
print(f"Всего материалов в базе: {len(materials)}")

for i, material in enumerate(materials, 1):
    print(f"\n{i}. {material.get('title', 'Без названия')}")
    print(f"   Тип: {material.get('type', 'Неизвестно')}")
    print(f"   Раздел: {material.get('section_name', 'Неизвестно')}")
    print(f"   Категория: {material.get('category', 'Неизвестно')}")
    print(f"   Тема: {material.get('topic_name', 'Без темы')}")
    
    if material.get("type") == "file":
        file_path = material.get("file_path")
        print(f"   Путь: {file_path}")
        if file_path and os.path.exists(file_path):
            size = os.path.getsize(file_path)
            print(f"   ✅ Файл существует, размер: {size // 1024} KB")
        else:
            print(f"   ❌ Файл НЕ найден!")

print("\n" + "=" * 50)
