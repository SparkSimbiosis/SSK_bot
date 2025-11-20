import asyncio
import os
from aiogram import Bot, Dispatcher, types
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from aiogram.dispatcher import FSMContext
from dotenv import load_dotenv

from services.rack_calculator import RackCalculator
from services.drawing_generator import DrawingGenerator
from services.excel_exporter import ExcelExporter
from services.logic_router import PalletStates, ShelfStates, ProjectData
from utils.keyboards import *
from utils.helpers import number_format, calculate_pallet_capacity
from utils.constants import RACK_TYPES

# Загрузка переменных окружения
load_dotenv()

# Инициализация бота
bot = Bot(token=os.getenv('TELEGRAM_BOT_TOKEN'))
storage = MemoryStorage()
dp = Dispatcher(bot, storage=storage)

# Инициализация сервисов
rack_calculator = RackCalculator()
drawing_generator = DrawingGenerator()
excel_exporter = ExcelExporter()

# Хранилище данных пользователей
user_projects = {}

def get_user_project(user_id):
    """Получение или создание проекта пользователя"""
    if user_id not in user_projects:
        user_projects[user_id] = ProjectData()
    return user_projects[user_id]

@dp.message_handler(commands=['start', 'help'])
async def send_welcome(message: types.Message):
    """Обработчик команды /start"""
    welcome_text = (
        "🏗️ *Добро пожаловать в конструктор стеллажей SSK!*\n\n"
        "Я помогу вам спроектировать оптимальные стеллажные системы:\n"
        "• 📦 Паллетные стеллажи\n"
        "• 📚 Полочные стеллажи\n\n"
        "Выберите тип стеллажей для начала проектирования:"
    )
    
    await message.answer(welcome_text, parse_mode='Markdown', reply_markup=get_main_menu())

@dp.message_handler(lambda message: message.text == RACK_TYPES["pallet"])
async def start_pallet_design(message: types.Message):
    """Начало проектирования паллетных стеллажей"""
    project = get_user_project(message.from_user.id)
    project.reset()
    project.rack_type = "pallet"
    
    text = (
        "📦 *Проектирование паллетных стеллажей*\n\n"
        "Выберите тип паллеты:"
    )
    await message.answer(text, parse_mode='Markdown', reply_markup=get_pallet_type_keyboard())
    await PalletStates.waiting_for_pallet_type.set()

@dp.message_handler(state=PalletStates.waiting_for_pallet_type)
async def process_pallet_type(message: types.Message, state: FSMContext):
    """Обработка выбора типа паллеты"""
    pallet_names = [p["name"] for p in PALLET_TYPES.values()]
    if message.text not in pallet_names:
        await message.answer("Пожалуйста, выберите тип паллеты из предложенных вариантов:")
        return
    
    project = get_user_project(message.from_user.id)
    project.pallet_type = message.text
    
    await message.answer("⚖️ Введите вес одной паллеты с грузом (кг):")
    await PalletStates.waiting_for_pallet_weight.set()

@dp.message_handler(state=PalletStates.waiting_for_pallet_weight)
async def process_pallet_weight(message: types.Message, state: FSMContext):
    """Обработка веса паллеты"""
    try:
        weight = float(message.text)
        if weight <= 0 or weight > 5000:
            await message.answer("Введите корректный вес паллеты (1-5000 кг):")
            return
    except ValueError:
        await message.answer("Пожалуйста, введите число:")
        return
    
    project = get_user_project(message.from_user.id)
    project.pallet_weight = weight
    
    await message.answer("🏗️ Введите количество ярусов (уровней):")
    await PalletStates.waiting_for_levels.set()

@dp.message_handler(state=PalletStates.waiting_for_levels)
async def process_levels(message: types.Message, state: FSMContext):
    """Обработка количества ярусов"""
    try:
        levels = int(message.text)
        if levels < 1 or levels > 10:
            await message.answer("Введите корректное количество ярусов (1-10):")
            return
    except ValueError:
        await message.answer("Пожалуйста, введите целое число:")
        return
    
    project = get_user_project(message.from_user.id)
    project.levels = levels
    
    await message.answer("📏 Введите высоту паллеты с грузом (мм):")
    await PalletStates.waiting_for_pallet_height.set()

@dp.message_handler(state=PalletStates.waiting_for_pallet_height)
async def process_pallet_height(message: types.Message, state: FSMContext):
    """Обработка высоты паллеты"""
    try:
        height = int(message.text)
        if height < 100 or height > 3000:
            await message.answer("Введите корректную высоту паллеты (100-3000 мм):")
            return
    except ValueError:
        await message.answer("Пожалуйста, введите число:")
        return
    
    project = get_user_project(message.from_user.id)
    project.pallet_height = height
    
    await message.answer("📐 Введите длину ряда стеллажей (мм):")
    await PalletStates.waiting_for_row_length.set()

@dp.message_handler(state=PalletStates.waiting_for_row_length)
async def process_row_length(message: types.Message, state: FSMContext):
    """Обработка длины ряда"""
    try:
        length = int(message.text)
        if length < 1000 or length > 50000:
            await message.answer("Введите корректную длину ряда (1000-50000 мм):")
            return
    except ValueError:
        await message.answer("Пожалуйста, введите число:")
        return
    
    project = get_user_project(message.from_user.id)
    project.row_length = length
    
    await message.answer("🔢 Введите количество рядов стеллажей:")
    await PalletStates.waiting_for_rows.set()

@dp.message_handler(state=PalletStates.waiting_for_rows)
async def process_rows(message: types.Message, state: FSMContext):
    """Обработка количества рядов"""
    try:
        rows = int(message.text)
        if rows < 1 or rows > 20:
            await message.answer("Введите корректное количество рядов (1-20):")
            return
    except ValueError:
        await message.answer("Пожалуйста, введите целое число:")
        return
    
    project = get_user_project(message.from_user.id)
    project.rows = rows
    
    await message.answer("🚛 Выберите ширину рабочего коридора:", reply_markup=get_corridor_keyboard())
    await PalletStates.waiting_for_corridor.set()

@dp.message_handler(state=PalletStates.waiting_for_corridor)
async def process_corridor(message: types.Message, state: FSMContext):
    """Обработка ширины коридора"""
    corridor_values = list(OPERATION_CORRIDORS.values())
    if message.text not in corridor_values:
        await message.answer("Пожалуйста, выберите ширину коридора из предложенных вариантов:")
        return
    
    project = get_user_project(message.from_user.id)
    # Находим ключ по значению
    for width, description in OPERATION_CORRIDORS.items():
        if description == message.text:
            project.corridor_width = width
            break
    
    # Показываем сводку и предлагаем рассчитать
    await show_pallet_summary(message, project)
    await state.finish()

async def show_pallet_summary(message: types.Message, project):
    """Показать сводку по паллетным стеллажам"""
    capacity = calculate_pallet_capacity(project.rows, project.levels, project.rows * 2)
    
    summary_text = (
        "✅ *Паллетные стеллажи - предварительный бриф:*\n\n"
        f"• Тип паллеты: {project.pallet_type}\n"
        f"• Вес: {project.pallet_weight} кг\n"
        f"• Ярусов: {project.levels}\n"
        f"• Высота паллеты: {number_format(project.pallet_height)} мм\n"
        f"• Длина ряда: {number_format(project.row_length)} мм\n"
        f"• Количество рядов: {project.rows}\n"
        f"• Проезд: {number_format(project.corridor_width)} мм\n"
        f"• Вместимость: ~{capacity} паллет\n\n"
        f"⏳ Следующим шагом бот подберёт оптимальный профиль и создаст схему."
    )
    
    await message.answer(summary_text, parse_mode='Markdown', reply_markup=get_calculation_keyboard())

@dp.message_handler(lambda message: message.text == "🔧 Рассчитать проект")
async def calculate_project(message: types.Message):
    """Расчет проекта стеллажей"""
    user_id = message.from_user.id
    project = get_user_project(user_id)
    
    if project.rack_type == "pallet" and project.is_pallet_complete():
        await calculate_pallet_project(message, project)
    elif project.rack_type == "shelf" and project.is_shelf_complete():
        await calculate_shelf_project(message, project)
    else:
        await message.answer("❌ Не все параметры заполнены. Пожалуйста, завершите ввод данных.")

async def calculate_pallet_project(message: types.Message, project):
    """Расчет паллетного проекта"""
    await message.answer("🔄 Начинаю расчет проекта...")
    
    try:
        # Расчет профилей
        params = project.get_pallet_params()
        calculation_result = rack_calculator.calculate_pallet_rack(params)
        
        # Генерация чертежа
        await message.answer("📐 Генерирую чертеж...")
        drawing_path = drawing_generator.generate_pallet_rack_drawing(params, calculation_result)
        
        # Создание спецификации
        await message.answer("📊 Формирую спецификацию...")
        spec_path = excel_exporter.create_pallet_specification(params, calculation_result)
        
        # Отправка результатов
        with open(drawing_path, 'rb') as photo:
            await message.answer_photo(
                photo,
                caption=generate_results_caption(project.rack_type, calculation_result)
            )
        
        with open(spec_path, 'rb') as document:
            await message.answer_document(
                document,
                caption="📋 Спецификация материалов"
            )
        
        await message.answer(
            "✅ Проект успешно сгенерирован!\n"
            "Вы можете начать новый проект или изменить параметры текущего.",
            reply_markup=get_calculation_keyboard()
        )
        
    except Exception as e:
        await message.answer(f"❌ Произошла ошибка при расчете: {str(e)}")
        print(f"Error: {e}")

def generate_results_caption(rack_type, calculation_result):
    """Генерация подписи к результатам"""
    if rack_type == "pallet":
        return (
            f"🏗️ *Результаты расчета паллетных стеллажей*\n\n"
            f"• Вместимость: {calculation_result['total_capacity']} паллет\n"
            f"• Рамы: {calculation_result['frame_profile']['Профиль']} × {calculation_result['frames_count']} шт\n"
            f"• Траверсы: {calculation_result['beam_profile']['Профиль']} × {calculation_result['beams_count']} шт\n"
            f"• Перемычки: {calculation_result['crossbar_profile']['Профиль']} × {calculation_result['crossbars_count']} шт"
        )
    else:
        return (
            f"📚 *Результаты расчета полочных стеллажей*\n\n"
            f"• Количество полок: {calculation_result['total_shelves']}\n"
            f"• Рамы: {calculation_result['frame_profile']['Профиль']} × {calculation_result['frames_count']} шт\n"
            f"• Полки: {calculation_result['beam_profile']['Профиль']} × {calculation_result['beams_count']} шт"
        )

# Аналогичные обработчики для полочных стеллажей...
@dp.message_handler(lambda message: message.text == RACK_TYPES["shelf"])
async def start_shelf_design(message: types.Message):
    """Начало проектирования полочных стеллажей"""
    project = get_user_project(message.from_user.id)
    project.reset()
    project.rack_type = "shelf"
    
    text = (
        "📚 *Проектирование полочных стеллажей*\n\n"
        "Введите ширину одной полки (мм):"
    )
    await message.answer(text, parse_mode='Markdown')
    await ShelfStates.waiting_for_shelf_width.set()

@dp.message_handler(state=ShelfStates.waiting_for_shelf_width)
async def process_shelf_width(message: types.Message, state: FSMContext):
    """Обработка ширины полки"""
    try:
        width = int(message.text)
        if width < 100 or width > 3000:
            await message.answer("Введите корректную ширину полки (100-3000 мм):")
            return
    except ValueError:
        await message.answer("Пожалуйста, введите число:")
        return
    
    project = get_user_project(message.from_user.id)
    project.shelf_width = width
    
    await message.answer("📏 Введите глубину полки (мм):")
    await ShelfStates.waiting_for_shelf_depth.set()

# ... остальные обработчики для полочных стеллажей

@dp.message_handler(lambda message: message.text in ["⬅️ Назад", "⬅️ Главное меню", "📝 Изменить параметры"])
async def handle_navigation(message: types.Message):
    """Обработка навигации"""
    if message.text == "⬅️ Главное меню":
        await send_welcome(message)
    elif message.text == "📝 Изменить параметры":
        project = get_user_project(message.from_user.id)
        if project.rack_type == "pallet":
            await show_pallet_summary(message, project)
        # Аналогично для полочных

if __name__ == '__main__':
    # Создание необходимых директорий
    os.makedirs('media/generated_images', exist_ok=True)
    os.makedirs('data', exist_ok=True)
    
    print("Бот запущен...")
    asyncio.run(dp.start_polling())