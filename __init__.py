"""
游戏核心模块
提供游戏的核心功能组件
"""

from .game_settings import GameSettings
from .resource_manager import ResourceManager
from .image_manager import ImageManager
from .audio_manager import AudioManager
from .font_manager import FontManager
from .event_bus import EventBus, GameEvents
from .screen_manager import ScreenManager
from .state_manager import StateManager, GameState
from .game import GameCore
from .player import Player
from .backpack import Backpack, Item, ItemData, ItemType, ItemRarity, EquipmentSlot
from .talent_system import TalentSystem, Talent, TalentData, TalentRarity

__all__ = [
    # 配置
    'GameSettings',
    
    # 资源管理器
    'ResourceManager',
    'ImageManager',
    'AudioManager',
    'FontManager',
    
    # 事件系统
    'EventBus', 'GameEvents',
    
    # 显示管理
    'ScreenManager',
    
    # 状态管理
    'StateManager', 'GameState',
    
    # 游戏逻辑
    'GameCore',
    'Player',
    'Backpack', 'Item', 'ItemData', 'ItemType', 'ItemRarity', 'EquipmentSlot',
    'TalentSystem', 'Talent', 'TalentData', 'TalentRarity',
]