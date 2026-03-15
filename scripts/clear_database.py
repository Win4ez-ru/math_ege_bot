#!/usr/bin/env python3
"""
Скрипт для очистки базы данных
"""

import sys
import os
import json
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_manager import db

def clear_database():
    """Очищает все вопросы из базы данных"""
    
    print("⚠️  ВНИМАНИЕ! Это удалит ВСЕ вопросы из базы данных!")
    print("Нажмите Ctrl+C для отмены или Enter для продолжения...")
    input()
    
    # Очищаем все вопросы
    if "quizzes" in db.data:
        db.data["quizzes"] = {}
    
    # Сохраняем изменения
    db.save()
    
    print("✅ База данных очищена!")
    print("Теперь вы можете добавлять новые вопросы через панель учителя.")

if __name__ == "__main__":
    clear_database()
    