from aiogram.dispatcher.filters.state import State, StatesGroup

class PalletStates(StatesGroup):
    """Состояния для паллетных стеллажей"""
    waiting_for_pallet_type = State()
    waiting_for_pallet_weight = State()
    waiting_for_levels = State()
    waiting_for_pallet_height = State()
    waiting_for_row_length = State()
    waiting_for_rows = State()
    waiting_for_corridor = State()
    waiting_for_arrangement = State()

class ShelfStates(StatesGroup):
    """Состояния для полочных стеллажей"""
    waiting_for_shelf_width = State()
    waiting_for_shelf_depth = State()
    waiting_for_shelf_height = State()
    waiting_for_shelf_levels = State()
    waiting_for_shelf_load = State()
    waiting_for_shelf_sections = State()

class ProjectData:
    """Класс для хранения данных проекта"""
    def __init__(self):
        self.reset()
    
    def reset(self):
        self.rack_type = None
        # Паллетные параметры
        self.pallet_type = None
        self.pallet_weight = None
        self.levels = None
        self.pallet_height = None
        self.row_length = None
        self.rows = None
        self.corridor_width = None
        self.arrangement = None
        # Полочные параметры
        self.shelf_width = None
        self.shelf_depth = None
        self.shelf_height = None
        self.shelf_levels = None
        self.shelf_load = None
        self.shelf_sections = None
    
    def get_pallet_params(self):
        """Получение параметров паллетного стеллажа"""
        return {
            'pallet_type': self.pallet_type,
            'pallet_weight': self.pallet_weight,
            'levels': self.levels,
            'pallet_height': self.pallet_height,
            'row_length': self.row_length,
            'rows': self.rows,
            'corridor_width': self.corridor_width,
            'arrangement': self.arrangement
        }
    
    def get_shelf_params(self):
        """Получение параметров полочного стеллажа"""
        return {
            'shelf_width': self.shelf_width,
            'shelf_depth': self.shelf_depth,
            'shelf_height': self.shelf_height,
            'levels': self.shelf_levels,
            'shelf_load': self.shelf_load,
            'sections': self.shelf_sections
        }
    
    def is_pallet_complete(self):
        """Проверка полноты данных для паллетных стеллажей"""
        return all([
            self.pallet_type, self.pallet_weight, self.levels,
            self.pallet_height, self.row_length, self.rows
        ])
    
    def is_shelf_complete(self):
        """Проверка полноты данных для полочных стеллажей"""
        return all([
            self.shelf_width, self.shelf_depth, self.shelf_height,
            self.shelf_levels, self.shelf_load, self.shelf_sections
        ])