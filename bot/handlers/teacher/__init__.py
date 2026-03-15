"""
Инициализация пакета teacher
"""
from .main import handle_teacher_message
from .upload import (
    handle_section_for_upload, handle_category_choice,
    handle_topic_for_upload, handle_file_upload,
    handle_link_upload
)
from .homework import (
    start_homework_creation, handle_simple_student_choice,
    handle_section_for_homework, handle_homework_title,
    handle_homework_description, handle_homework_files,
    handle_homework_file_upload, finalize_homework
)
from .progress import (
    start_progress, handle_progress_student,
    handle_progress_section, handle_progress_topic,
    handle_progress_grade
)
from .file_management import (
    show_file_management, handle_section_for_delete,
    handle_file_for_delete, handle_delete_confirmation
)
from .homework_check import (
    check_homework, handle_check_menu, show_new_submissions,
    show_archive_submissions, handle_check_student,
    handle_check_homework, show_new_homework_for_grading,
    show_archived_homework, handle_check_grading
)
from .stats import show_stats
from .students import (
    show_students_menu, handle_students_menu,
    handle_student_for_delete, confirm_student_deletion,
    handle_student_for_rename, handle_new_student_name,
    show_students_list
)
from .student_sheet import (
    show_sheet_management, handle_sheet_menu,
    handle_student_for_sheet, handle_sheet_url
)

__all__ = [
    'handle_teacher_message',
    # Upload
    'handle_section_for_upload', 'handle_category_choice',
    'handle_topic_for_upload', 'handle_file_upload',
    'handle_link_upload',
    # Homework
    'start_homework_creation', 'handle_simple_student_choice',
    'handle_section_for_homework', 'handle_homework_title',
    'handle_homework_description', 'handle_homework_files',
    'handle_homework_file_upload', 'finalize_homework',
    # Progress
    'start_progress', 'handle_progress_student',
    'handle_progress_section', 'handle_progress_topic',
    'handle_progress_grade',
    # File Management
    'show_file_management', 'handle_section_for_delete',
    'handle_file_for_delete', 'handle_delete_confirmation',
    # Homework Check
    'check_homework', 'handle_check_menu', 'show_new_submissions',
    'show_archive_submissions', 'handle_check_student',
    'handle_check_homework', 'show_new_homework_for_grading',
    'show_archived_homework', 'handle_check_grading',
    # Stats
    'show_stats',
    # Students
    'show_students_menu', 'handle_students_menu',
    'handle_student_for_delete', 'confirm_student_deletion',
    'handle_student_for_rename', 'handle_new_student_name',
    'show_students_list',
    # Student Sheets
    'show_sheet_management', 'handle_sheet_menu',
    'handle_student_for_sheet', 'handle_sheet_url'
]