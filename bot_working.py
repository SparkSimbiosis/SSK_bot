import os
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.contrib.fsm_storage.memory import MemoryStorage
from aiogram.dispatcher import FSMContext
from aiogram.dispatcher.filters.state import State, StatesGroup
from dotenv import load_dotenv

load_dotenv()

# Инициализация бота
TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
bot = Bot(token=TOKEN)
storage = MemoryStorage()
dp = Dispatcher(bot, storage=storage)

# Состояния для паллетных стеллажей
class PalletStates(StatesGroup):
    waiting_for_weight = State()
    waiting_for_levels = State()

@dp.message_handler(commands=['start', 'help'])
async def send_welcome(message: types.Message):
    """Обработчик команды /start"""
    welcome_text = (
        "🏗️ *Добро пожаловать в конструктор стеллажей SSK!*\n\n"
        "Я помогу вам спроектировать оптимальные стеллажные системы.\n\n"
        "Доступные команды:\n"
        "/pallet - проектирование паллетных стеллажей\n"
        "/shelf - проектирование полочных стеллажей\n"
        "/help - помощь"
    )
    
    keyboard = types.ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add("📦 Паллетные стеллажи")
    keyboard.add("📚 Полочные стеллажи")
    
    await message.answer(welcome_text, parse_mode='Markdown', reply_markup=keyboard)

@dp.message_handler(lambda message: message.text == "📦 Паллетные стеллажи")
@dp.message_handler(commands=['pallet'])
async def start_pallet_design(message: types.Message):
    """Начало проектирования паллетных стеллажей"""
    text = (
        "📦 *Проектирование паллетных стеллажей*\n\n"
        "Введите вес одной паллеты с грузом (кг):"
    )
    await message.answer(text, parse_mode='Markdown')
    await PalletStates.waiting_for_weight.set()

@dp.message_handler(state=PalletStates.waiting_for_weight)
async def process_pallet_weight(message: types.Message, state: FSMContext):
    """Обработка веса паллеты"""
    try:
        weight = float(message.text)
        if weight <= 0 or weight > 5000:
            await message.answer("Введите корректный вес паллеты (1-5000 кг):")
            return
        
        await state.update_data(weight=weight)
        await message.answer("🏗️ Введите количество ярусов (уровней):")
        await PalletStates.waiting_for_levels.set()
        
    except ValueError:
        await message.answer("Пожалуйста, введите число:")

@dp.message_handler(state=PalletStates.waiting_for_levels)
async def process_levels(message: types.Message, state: FSMContext):
    """Обработка количества ярусов"""
    try:
        levels = int(message.text)
        if levels < 1 or levels > 10:
            await message.answer("Введите корректное количество ярусов (1-10):")
            return
        
        user_data = await state.get_data()
        weight = user_data['weight']
        
        # Простой расчет (заглушка)
        capacity = levels * 2 * 3  # пример расчета
        
        result_text = (
            f"✅ *Результаты предварительного расчета:*\n\n"
            f"• Вес паллеты: {weight} кг\n"
            f"• Количество ярусов: {levels}\n"
            f"• Примерная вместимость: {capacity} паллет\n\n"
            f"Для точного расчета с чертежами и спецификацией используйте полную версию бота."
        )
        
        await message.answer(result_text, parse_mode='Markdown')
        await state.finish()
        
    except ValueError:
        await message.answer("Пожалуйста, введите целое число:")

@dp.message_handler(lambda message: message.text == "📚 Полочные стеллажи")
@dp.message_handler(commands=['shelf'])
async def start_shelf_design(message: types.Message):
    """Начало проектирования полочных стеллажей"""
    await message.answer(
        "📚 *Проектирование полочных стеллажей*\n\n"
        "Функционал в разработке. Скоро будет доступен!",
        parse_mode='Markdown'
    )

@dp.message_handler()
async def handle_other_messages(message: types.Message):
    """Обработка остальных сообщений"""
    await message.answer(
        "Используйте кнопки меню или команды:\n"
        "/start - начать работу\n"
        "/pallet - паллетные стеллажи\n"
        "/shelf - полочные стеллажи"
    )

if __name__ == '__main__':
    print("🤖 Бот запускается...")
    print("📱 Найдите бота в Telegram и отправьте /start")
    asyncio.run(dp.start_polling())