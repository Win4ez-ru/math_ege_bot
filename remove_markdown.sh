#!/bin/bash

echo "Удаляем parse_mode='Markdown' из файлов..."

# Teacher.py
sed -i '' 's/parse_mode="Markdown",//g' bot/handlers/teacher.py
sed -i '' 's/parse_mode="Markdown"//g' bot/handlers/teacher.py

# Student.py
sed -i '' 's/parse_mode="Markdown",//g' bot/handlers/student.py
sed -i '' 's/parse_mode="Markdown"//g' bot/handlers/student.py

# Start.py
sed -i '' 's/parse_mode="Markdown",//g' bot/handlers/start.py
sed -i '' 's/parse_mode="Markdown"//g' bot/handlers/start.py

# Homework_answers.py
sed -i '' 's/parse_mode="Markdown",//g' bot/handlers/homework_answers.py
sed -i '' 's/parse_mode="Markdown"//g' bot/handlers/homework_answers.py

echo "Готово!"
