"""
Обработчик прохождения квизов для учеников
"""

import random
from telegram import Update
from telegram.ext import ContextTypes
from database.db_manager import db
from bot.data.answer_bank import ANSWER_BANK, TOPIC_TO_BANK
from bot.keyboards import get_quiz_options_keyboard, get_quiz_restart_keyboard


# Хранилище сессий квизов
quiz_sessions = {}


def generate_smart_wrong_answers(correct_answer, answer_bank, count=3):
    """
    Умная генерация неправильных ответов
    
    Генерирует варианты, которые ученик может получить при типичных ошибках:
    - Забыл порядок действий (+1/-1)
    - Умножил вместо сложения (×2)
    - Разделил вместо умножения (/2)
    - Потерял знак (-)
    - Ошибка в степени (×10, /10)
    - Перепутал формулы (похожие числа)
    """
    wrong_answers = []
    
    # Пытаемся преобразовать ответ в число
    try:
        correct_num = float(correct_answer)
        is_number = True
    except:
        is_number = False
    
    if is_number:
        print(f"🔢 Генерация вариантов для числа {correct_num}")
        
        # Список типичных ошибок с пояснениями
        error_patterns = [
            (1, "❌ Забыл единицу"),
            (-1, "❌ Недоучёл"),
            (2, "❌ Умножил вместо сложения"),
            (0.5, "❌ Разделил вместо умножения"),
            (10, "❌ Ошибка в разрядности"),
            (-10, "❌ Ошибка в разрядности со знаком"),
            (correct_num * 2, "❌ Удвоил результат"),
            (correct_num / 2, "❌ Поделил результат"),
            (correct_num + 10, "❌ Прибавил лишнее"),
            (correct_num - 10, "❌ Отнял лишнее"),
            (correct_num * 1.5, "❌ Ошибка в коэффициенте"),
            (correct_num * 0.75, "❌ Неправильная формула"),
        ]
        
        # Сначала ищем в базе близкие числа (они более реалистичные)
        numeric_bank = []
        for ans in answer_bank:
            try:
                num = float(ans)
                numeric_bank.append((num, ans))
            except:
                pass
        
        if numeric_bank:
            # Сортируем по близости к правильному ответу
            numeric_bank.sort(key=lambda x: abs(x[0] - correct_num))
            
            # Берем близкие числа (кроме самого правильного)
            for num, ans in numeric_bank:
                if ans != correct_answer and ans not in wrong_answers:
                    # Проверяем, что ответ не слишком далёк (в пределах 10% или ±5)
                    if abs(num - correct_num) <= max(5, correct_num * 0.1):
                        wrong_answers.append(ans)
                        print(f"  📌 Из базы: {ans} (отклонение {abs(num - correct_num):.2f})")
                        if len(wrong_answers) >= count:
                            break
        
        # Если не хватает, добавляем типичные ошибки
        if len(wrong_answers) < count:
            for pattern in error_patterns:
                if isinstance(pattern[0], (int, float)):
                    mistake = pattern[0]
                else:
                    mistake = pattern[0](correct_num) if callable(pattern[0]) else pattern[0]
                
                # Форматируем число
                if isinstance(mistake, (int, float)):
                    if mistake.is_integer():
                        mistake_str = str(int(mistake))
                    else:
                        mistake_str = str(round(mistake, 2))
                else:
                    mistake_str = str(mistake)
                
                # Проверяем, что ответ не совпадает с правильным и не дублируется
                if (mistake_str != correct_answer and 
                    mistake_str not in wrong_answers and
                    abs(float(mistake_str) - correct_num) > 0.01):  # Не слишком близко к правильному
                    
                    wrong_answers.append(mistake_str)
                    print(f"  📌 По шаблону: {mistake_str}")
                    
                    if len(wrong_answers) >= count:
                        break
        
        # Если всё ещё не хватает, добавляем случайные из базы
        if len(wrong_answers) < count:
            other_answers = [a for a in answer_bank if a != correct_answer and a not in wrong_answers]
            random.shuffle(other_answers)
            for ans in other_answers:
                wrong_answers.append(ans)
                print(f"  📌 Случайно: {ans}")
                if len(wrong_answers) >= count:
                    break
    
    else:
        # Для нечисловых ответов - умный подбор
        print(f"🔤 Генерация вариантов для текстового ответа: {correct_answer}")
        
        # Ищем похожие ответы в базе
        similar = []
        for ans in answer_bank:
            if ans != correct_answer:
                # Проверяем частичное совпадение
                if (correct_answer.lower() in ans.lower() or 
                    ans.lower() in correct_answer.lower() or
                    any(word in ans.lower() for word in correct_answer.lower().split())):
                    similar.append(ans)
        
        if similar:
            random.shuffle(similar)
            wrong_answers = similar[:count]
            print(f"  📌 Похожие: {wrong_answers}")
        
        # Если не хватает, добавляем случайные
        if len(wrong_answers) < count:
            other_answers = [a for a in answer_bank if a != correct_answer and a not in wrong_answers]
            random.shuffle(other_answers)
            wrong_answers.extend(other_answers[:count - len(wrong_answers)])
    
    # Если всё ещё не хватает, добавляем заглушки
    while len(wrong_answers) < count:
        placeholder = f"[вариант {len(wrong_answers)+1}]"
        wrong_answers.append(placeholder)
        print(f"  📌 Заглушка: {placeholder}")
    
    print(f"✅ Итоговые варианты: {wrong_answers}")
    return wrong_answers[:count]

async def start_quiz(update: Update, context: ContextTypes.DEFAULT_TYPE, section_id, topic_id):
    """Начать квиз по выбранной теме"""
    if update.callback_query:
        user_id = update.callback_query.from_user.id
        chat_id = update.callback_query.message.chat_id
        message = update.callback_query.message
    else:
        user_id = update.effective_user.id
        chat_id = update.effective_chat.id
        message = update.message
    
    print(f"🎮 Начинаем квиз для пользователя {user_id}, тема: {topic_id}")
    
    # Получаем все вопросы по теме
    all_questions = db.get_quiz_questions(section_id, topic_id)
    
    if not all_questions:
        await message.reply_text("❌ В этой теме пока нет вопросов.")
        return
    
    print(f"✅ Всего вопросов в базе: {len(all_questions)}")
    
    # Сохраняем сессию - ВСЕ СЧЕТЧИКИ С НУЛЯ!
    quiz_sessions[user_id] = {
        "section_id": section_id,
        "topic_id": topic_id,
        "all_questions": all_questions.copy(),
        "used_questions": [],
        "current_question": None,
        "current_options": None,
        "message_id": None,
        "chat_id": chat_id,
        "has_photo": False,
        "stats": {
            "total": 0,      # НАЧИНАЕМ С 0
            "correct": 0
        },
        "first_question": True  # Флаг первого вопроса
    }
    
    # Показываем первый вопрос (БЕЗ увеличения счетчика)
    await show_question(update, context, user_id, is_first=True)


async def show_question(update: Update, context: ContextTypes.DEFAULT_TYPE, user_id, is_first=False):
    """Показать вопрос"""
    session = quiz_sessions.get(user_id)
    if not session:
        return
    
    # Получаем доступные вопросы
    all_questions = session["all_questions"]
    used_questions = session.get("used_questions", [])
    
    # Если все вопросы использованы, начинаем заново
    if len(used_questions) >= len(all_questions):
        session["used_questions"] = []
        used_questions = []
    
    # Выбираем вопрос, который еще не использовали
    available_indices = [i for i in range(len(all_questions)) if i not in used_questions]
    if not available_indices:
        available_indices = list(range(len(all_questions)))
        session["used_questions"] = []
    
    question_idx = random.choice(available_indices)
    question = all_questions[question_idx]
    
    # Добавляем в использованные
    used_questions.append(question_idx)
    session["used_questions"] = used_questions
    session["current_question"] = question
    
    # УВЕЛИЧИВАЕМ СЧЕТЧИК ТОЛЬКО ЕСЛИ ЭТО НЕ ПЕРВЫЙ ВОПРОС
    if not is_first:
        session["stats"]["total"] += 1
    
    # Статистика
    stats = session["stats"]
    accuracy = int((stats["correct"] / stats["total"] * 100)) if stats["total"] > 0 else 0
    
    # Текст вопроса
    text = f"📊 **Счёт:** ✅ {stats['correct']}  |  ❌ {stats['total'] - stats['correct']}  |  📈 {accuracy}%\n"
    text += f"┗━━━━━━━━━━━━━━━━━━━━\n\n"
    text += f"**{question['question_text']}**\n\n"
    
    # Получаем правильный ответ
    correct_answer = question['options'][question['correct_option']]
    
    # Получаем базу ответов для этой темы
    bank_key = TOPIC_TO_BANK.get(session["topic_id"], "calculations")
    answer_bank = ANSWER_BANK[bank_key]["answers"]
    
    # Генерируем неправильные ответы с умным подбором
    wrong_answers = generate_smart_wrong_answers(correct_answer, answer_bank, count=3)
    
    # Формируем все варианты
    all_options = wrong_answers + [correct_answer]
    random.shuffle(all_options)
    
    # Сохраняем для проверки
    session["current_options"] = all_options
    session["correct_answer"] = correct_answer
    
    # Создаем клавиатуру
    reply_markup = get_quiz_options_keyboard(all_options)
    
    print(f"📊 Показываем вопрос. Статистика: {stats['correct']}/{stats['total']}")
    
    # Удаляем старое сообщение
    if session.get("message_id"):
        try:
            await context.bot.delete_message(
                chat_id=session["chat_id"],
                message_id=session["message_id"]
            )
        except:
            pass
    
    # Отправляем новое сообщение
    try:
        if question.get("question_image"):
            sent_msg = await context.bot.send_photo(
                chat_id=session["chat_id"],
                photo=question["question_image"],
                caption=text,
                parse_mode="Markdown",
                reply_markup=reply_markup
            )
        else:
            sent_msg = await context.bot.send_message(
                chat_id=session["chat_id"],
                text=text,
                parse_mode="Markdown",
                reply_markup=reply_markup
            )
        
        session["message_id"] = sent_msg.message_id
        session["has_photo"] = bool(question.get("question_image"))
        
    except Exception as e:
        print(f"❌ Ошибка при отправке вопроса: {e}")


async def handle_quiz_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка ответа на вопрос"""
    query = update.callback_query
    await query.answer()
    
    data = query.data
    user_id = query.from_user.id
    
    print(f"📨 Получен ответ: {data}")
    
    if data == "qf":
        await finish_quiz(update, context, user_id)
        return
    
    if not data.startswith("qa_"):
        return
    
    try:
        selected_idx = int(data.split("_")[1])
    except:
        return
    
    session = quiz_sessions.get(user_id)
    if not session:
        await query.message.reply_text("❌ Сессия потеряна. Начните заново.")
        return
    
    # Проверяем ответ
    selected_text = session["current_options"][selected_idx]
    correct_answer = session["correct_answer"]
    
    is_correct = (selected_text == correct_answer)
    
    # Обновляем статистику
    if is_correct:
        session["stats"]["correct"] += 1
        feedback = "✅ **Правильно!**"
    else:
        feedback = f"❌ **Неправильно.**\nПравильный ответ: **{correct_answer}**"
    
    print(f"📊 Ответ: {'✅' if is_correct else '❌'} Статистика: {session['stats']['correct']}/{session['stats']['total']}")
    
    # Отправляем обратную связь
    await query.answer(text=feedback.replace("*", ""), show_alert=False)
    
    # Показываем следующий вопрос (уже НЕ первый)
    await show_question(update, context, user_id, is_first=False)


async def finish_quiz(update: Update, context: ContextTypes.DEFAULT_TYPE, user_id):
    """Завершение квиза"""
    session = quiz_sessions.pop(user_id, None)
    
    if not session:
        return
    
    stats = session["stats"]
    accuracy = int((stats["correct"] / stats["total"] * 100)) if stats["total"] > 0 else 0
    
    # Удаляем сообщение с последним вопросом
    if session.get("message_id"):
        try:
            await context.bot.delete_message(
                chat_id=session["chat_id"],
                message_id=session["message_id"]
            )
        except:
            pass
    
    # Отправляем результат
    text = (
        f"🏁 **Квиз завершен!**\n\n"
        f"📊 **Ваш результат:**\n"
        f"✅ Правильных: {stats['correct']}\n"
        f"❌ Неправильных: {stats['total'] - stats['correct']}\n"
        f"📈 Точность: {accuracy}%\n\n"
        f"Хотите попробовать еще раз?"
    )
    
    try:
        if update.callback_query:
            await update.callback_query.message.reply_text(
                text, 
                parse_mode="Markdown", 
                reply_markup=get_quiz_restart_keyboard()
            )
        else:
            await context.bot.send_message(
                chat_id=session["chat_id"],
                text=text,
                parse_mode="Markdown",
                reply_markup=get_quiz_restart_keyboard()
            )
    except Exception as e:
        print(f"❌ Ошибка при завершении: {e}")