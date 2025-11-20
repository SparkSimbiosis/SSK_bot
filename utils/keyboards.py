from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from .constants import PALLET_TYPES, RACK_TYPES, OPERATION_CORRIDORS

def get_main_menu():
    """Главное меню выбора типа стеллажей"""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(KeyboardButton(RACK_TYPES["pallet"]))
    keyboard.add(KeyboardButton(RACK_TYPES["shelf"]))
    return keyboard

def get_pallet_type_keyboard():
    """Клавиатура выбора типа паллет"""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    for pallet_type in PALLET_TYPES.values():
        keyboard.add(KeyboardButton(pallet_type["name"]))
    keyboard.add(KeyboardButton("⬅️ Назад"))
    return keyboard

def get_corridor_keyboard():
    """Клавиатура выбора ширины проезда"""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    for width, description in OPERATION_CORRIDORS.items():
        keyboard.add(KeyboardButton(description))
    keyboard.add(KeyboardButton("⬅️ Назад"))
    return keyboard

def get_yes_no_keyboard():
    """Клавиатура Да/Нет"""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(KeyboardButton("✅ Да"))
    keyboard.add(KeyboardButton("❌ Нет"))
    keyboard.add(KeyboardButton("⬅️ Назад"))
    return keyboard

def get_calculation_keyboard():
    """Клавиатура после сбора данных"""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(KeyboardButton("🔧 Рассчитать проект"))
    keyboard.add(KeyboardButton("📝 Изменить параметры"))
    keyboard.add(KeyboardButton("⬅️ Главное меню"))
    return keyboard

def get_rack_arrangement_keyboard():
    """Клавиатура выбора расположения стеллажей"""
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(KeyboardButton("🏗️ Обычное расположение"))
    keyboard.add(KeyboardButton("🔄 Вертикальные ряды")) 
    keyboard.add(KeyboardButton("⬅️ Назад"))
    return keyboard