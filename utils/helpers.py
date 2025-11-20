import math
from .constants import PALLET_TYPES

def number_format(number, decimals=0, dec_point=',', thousands_sep=' '):
    """Форматирование чисел (аналог JS number_format)"""
    try:
        number = float(number)
        if math.isnan(number):
            return "0"
    except (ValueError, TypeError):
        return "0"
    
    # Округление
    number = round(number, decimals)
    
    # Разделение на целую и дробную части
    parts = str(number).split('.')
    integer_part = parts[0]
    
    # Добавление разделителей тысяч
    if thousands_sep:
        integer_part = format(int(integer_part), ',').replace(',', thousands_sep)
    
    # Обработка дробной части
    if decimals > 0:
        if len(parts) > 1:
            decimal_part = parts[1].ljust(decimals, '0')[:decimals]
        else:
            decimal_part = '0' * decimals
        return integer_part + dec_point + decimal_part
    else:
        return integer_part

def calculate_aspect_ratio(real_length, real_width, screen_width, screen_height):
    """Расчет коэффициента масштабирования для чертежей"""
    if real_length / real_width > screen_width / screen_height:
        window_width = screen_width
        window_height = real_width * (screen_width) / real_length
    else:
        window_width = real_length * (screen_height) / real_width
        window_height = screen_height
    
    return window_height / real_width

def calculate_pallet_capacity(rows, levels, sections, pallets_per_section=3):
    """Расчет количества паллетомест"""
    return sections * levels * pallets_per_section

def calculate_storage_volume(pallet_type, pallet_height, capacity):
    """Расчет объема хранения"""
    pallet_data = next((p for p in PALLET_TYPES.values() if p["name"] == pallet_type), None)
    if pallet_data:
        return capacity * pallet_data["square"] * (pallet_height / 1000)
    return 0