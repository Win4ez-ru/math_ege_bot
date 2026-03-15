"""
Инициализация пакета handlers
"""
from . import start
from . import student
from . import teacher
from . import callback_handler
from . import homework_answers
from . import teacher_quiz_creator
from . import quiz_player
# from . import student_management  # Закомментируйте или удалите эту строку

__all__ = [
    'start',
    'student',
    'teacher',
    'callback_handler',
    'homework_answers',
    'teacher_quiz_creator',
    'quiz_player',
    # 'student_management'  # Уберите из __all__
]